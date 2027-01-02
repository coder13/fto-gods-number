"""Compute an acyclic one-turn transfer closure from pooled pre-direct seeds.

Families without archived pre-direct inputs are assumed available in full.
For the others, only archived pre-direct witnesses seed the closure. New
witnesses use the actual previously available scramble, never the final
direct-solve ledger. The result is a conditional schedule, not global novelty.
"""
import argparse
import gzip
import json
from pathlib import Path
import sys
import time

from global_checker_pooled_schedule import ROOT,PILOT,digest
from global_checker_body_union import body_keys,corner_key
from model import corner_tree,frames,group_actions,moves,play,require
from extend23 import rename

def decode(w):
    return tuple(int(c,16) for c in w) if w!='-' else ()

def encode(w):
    return ''.join(format(c,'x') for c in w) or '-'

def expected_gaps(report,stage):
    p=ROOT/'lower/h200/results'/f'global-checker-pooled-predirect{stage}.json'
    r=json.loads(p.read_text())
    require(r['report_sha256']==digest(report.read_bytes()),'pre-direct report binding')
    return r['completed_targets']-r['previously_available']

def run(report,output):
    sys.path.insert(0,str(PILOT))
    from wave_neighbor_cover import bundles
    from neighbor_transfer import simplify_any
    start= time.monotonic()
    r=json.loads(report.read_text())
    rows={b['source']:b for b in r['bodies']}
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    renames=[tuple(rename(p,range(16))) for p,_ in group_actions()]
    corners=sorted(corner_tree()); ci={c:i for i,c in enumerate(corners)}
    bodies={}; stabilizers={}; available={}; domains={}; seeded={}; assumed=[]
    for folder in bundles(r['stage']):
        parent=folder.parent
        for label,rec in json.loads((folder/'manifest.json').read_text()).items():
            n=int(label); rawbody=bytes.fromhex(rec['body'])
            low,ties=body_keys(rawbody,actions)
            require(low.hex()==rows[n]['body'] and low not in bodies,'body binding')
            bodies[low]=n
            stabilizers[low]=body_keys(low,actions)[1]
            available[n]={}
            domains[n]={ci[corner_key(c,stabilizers[low],actions)[0]] for c in corners}
            def add(i,w):
                ck,_,g=corner_key(corners[i],ties,actions)
                v=tuple(renames[g][x] for x in w)
                require(len(v)<=23 and play(ck+low,v) in frames,'seed replay')
                k=ci[ck]; old=available[n].get(k)
                if old is None or (len(v),v)<(len(old),old):
                    available[n][k]=v
            if (parent/'selection.json').exists() and (parent/'transferred.tsv').exists():
                for line in (parent/'transferred.tsv').read_text().splitlines():
                    i,w=line.split();add(int(i),decode(w))
                if (parent/'prefill.tsv').exists():
                    by_hash={digest(c+rawbody):i for i,c in enumerate(corners)}
                    for line in (parent/'prefill.tsv').read_text().splitlines():
                        h,w=line.split();add(by_hash[h],decode(w))
            else:
                assumed.append(n)
                raw=gzip.decompress((folder/f'{label}.txt.gz').read_bytes())
                require(digest(raw)==rec['ledger_sha256'],'source hash')
                lines=raw.decode().splitlines()
                require(lines[0]=='FTO1 '+rawbody.hex() and len(lines)==11521,'ledger')
                for i,w in enumerate(lines[1:]):add(i,decode(w))
            seeded[n]=len(available[n])
            require(set(available[n])<=domains[n],'seed domain')
    require(len(bodies)==r['stage'],'family count')
    initial=sum(len(domains[n])-len(available[n]) for n in available)
    require(initial==expected_gaps(report,r['stage']),'pre-direct seed count')
    routes={n:[] for n in available}
    for body,n in bodies.items():
        for m in range(16):
            moved=play(bytes(24)+body,(m,))[24:]
            low,ties=body_keys(moved,actions)
            if low in bodies and bodies[low]!=n:
                routes[n].append((m,bodies[low],low,ties[0]))
    inverse_colours=[bytes(c.index(i) for i in range(60))+bytes(range(60,256))
                     for p,c in actions]
    def undo_corner(corner,index):
        p,_=actions[index]
        invc=inverse_colours[index]
        out=bytearray(24)
        for j in range(24):out[p[j]]=invc[corner[j]]
        return bytes(out)
    inverse_bodies={n:b for b,n in bodies.items()}
    # Reverse the small missing set instead of scanning every available
    # corner. Every transporter to a canonical target differs by a target
    # body stabilizer, so these are all preimages for this route.
    incoming={n:[] for n in available}
    for n,rr in routes.items():
        for m,dest,low,g in rr:incoming[dest].append((n,m,g,low))
    proofs=[]; rounds=[]
    while True:
        offers={}
        for dest in available:
            missing=domains[dest]-set(available[dest])
            for k in sorted(missing):
                for n,m,g,low in incoming[dest]:
                    for h in stabilizers[low]:
                        corner=undo_corner(undo_corner(corners[k],h),g)
                        corner=bytes(corner[j] for j in moves[m^8][:24])
                        i=ci[corner]
                        if i not in available[n]:continue
                        v=simplify_any(m,available[n][i])
                        if v is None:continue
                        v=tuple(renames[h][renames[g][x]] for x in v)
                        key=(dest,k)
                        if key not in offers or (len(v),v)<(len(offers[key][0]),offers[key][0]):
                            offers[key]=(v,n,i,m,g,h)
        if not offers:break
        rounds.append(len(offers))
        for (dest,k),(v,n,i,m,g,h) in sorted(offers.items()):
            require(k in domains[dest] and len(v)<=23 and
                    play(corners[k]+inverse_bodies[dest],v) in frames,'closure replay')
            proofs.append(dict(round=len(rounds),target=dest,corner=k,source=n,
                               source_corner=i,move=m,first_action=g,
                               stabilizer_action=h,scramble=encode(v)))
        for (dest,k),(v,*_) in offers.items():available[dest][k]=v
    remaining=sum(len(domains[n])-len(available[n]) for n in available)
    require(initial-len(proofs)==remaining,'closure total')
    result=dict(report_sha256=digest(report.read_bytes()),assumed_complete=sorted(assumed),
        initial_missing=initial,rounds=rounds,additional_targets=len(proofs),
        remaining=remaining,proofs=proofs,seconds=round(time.monotonic()-start,3),
        scope='Conditional acyclic closure. Families without archived pre-direct inputs '
              'are assumed fully available. Within each round only prior-round witnesses '
              'are used. No global novelty claim.')
    with output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print({k:v for k,v in result.items() if k not in ('proofs','assumed_complete')})

def audit(report, evidence):
    sys.path.insert(0,str(PILOT))
    from wave_neighbor_cover import bundles
    from neighbor_transfer import simplify_any
    from extend23 import check
    from extend_gaps import transform
    r=json.loads(report.read_text()); e=json.loads(evidence.read_text())
    require(e['report_sha256']==digest(report.read_bytes()),'report binding')
    actions=list(group_actions())
    native=[(p,c+bytes(196)) for p,c in actions]
    renames=[tuple(rename(p,range(16))) for p,_ in actions]
    corners=sorted(corner_tree()); ci={c:i for i,c in enumerate(corners)}
    needed={w[k] for w in e['proofs'] for k in ('source','target')}
    bodies={}; known={}; assumed=set()
    for folder in bundles(r['stage']):
        parent=folder.parent
        for label,rec in json.loads((folder/'manifest.json').read_text()).items():
            n=int(label)
            if n not in needed:continue
            rawbody=bytes.fromhex(rec['body'])
            low,ties=body_keys(rawbody,native);bodies[n]=low;known[n]={}
            def add(i,w):
                ck,_,g=corner_key(corners[i],ties,native)
                v=tuple(renames[g][x] for x in w); k=ci[ck]
                require(len(v)<=23 and play(ck+low,v) in frames,'seed replay')
                old=known[n].get(k)
                if old is None or (len(v),v)<(len(old),old):known[n][k]=v
            if (parent/'selection.json').exists() and (parent/'transferred.tsv').exists():
                for line in (parent/'transferred.tsv').read_text().splitlines():
                    i,w=line.split();add(int(i),decode(w))
                if (parent/'prefill.tsv').exists():
                    hashes={digest(c+rawbody):i for i,c in enumerate(corners)}
                    for line in (parent/'prefill.tsv').read_text().splitlines():
                        h,w=line.split();add(hashes[h],decode(w))
            else:
                assumed.add(n)
                raw=gzip.decompress((folder/f'{label}.txt.gz').read_bytes())
                require(digest(raw)==rec['ledger_sha256'],'ledger hash')
                for i,w in enumerate(raw.decode().splitlines()[1:]):add(i,decode(w))
    require(set(bodies)==needed and assumed==set(e['assumed_complete'])&needed,'seed sources')
    require([w['round'] for w in e['proofs']]==sorted(w['round'] for w in e['proofs']),
            'round order')
    from itertools import groupby
    count=0
    for _,group in groupby(e['proofs'],key=lambda w:w['round']):
        pending={}
        for w in group:
            n,i,d,k=w['source'],w['source_corner'],w['target'],w['corner']
            require(i in known[n] and k not in known[d] and (d,k) not in pending,'dependency')
            v=simplify_any(w['move'],known[n][i])
            require(v is not None,'transfer')
            s=play(corners[i]+bodies[n],(w['move'],))
            for j in (w['first_action'],w['stabilizer_action']):
                p,c=actions[j];s=transform(s,p,c)
                v=tuple(renames[j][x] for x in v)
            target=corners[k]+bodies[d]
            require(s==target and encode(v)==w['scramble'] and len(v)<=23 and
                    play(target,v) in frames,'transport')
            check(target,v);pending[d,k]=v;count+=1
        for (d,k),v in pending.items():known[d][k]=v
    require(count==e['additional_targets'] and e['initial_missing']-count==e['remaining'],
            'totals')
    return dict(witnesses=count,evidence_sha256=digest(evidence.read_bytes()),
                scope='Dual replay and acyclic provenance audit on relevant seed families.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('report',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--audit',action='store_true');a=p.parse_args()
    if a.audit:print(json.dumps(audit(a.report,a.output),indent=2))
    else:run(a.report,a.output)
