"""Test acyclic two-turn transfers into the remaining pooled gaps.

The initial seeds and one-turn closure are those in the frozen stage report.
Each round uses only previously accepted scrambles.
"""
import argparse,gzip,json,sys,time
from pathlib import Path
from global_checker_pooled_schedule import ROOT,PILOT,digest
from global_checker_pooled_closure import decode,encode
from global_checker_body_union import body_keys,corner_key
from model import corner_tree,frames,group_actions,moves,play,require
from extend23 import rename

def run(report,closure,routes,output):
    sys.path.insert(0,str(PILOT))
    from wave_neighbor_cover import bundles
    from neighbor_transfer import simplify_any
    t=time.monotonic()
    r=json.loads(report.read_text());cl=json.loads(closure.read_text());rt=json.loads(routes.read_text())
    require(cl['report_sha256']==rt['report_sha256']==digest(report.read_bytes()),'report binding')
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    renames=[tuple(rename(p,range(16))) for p,_ in group_actions()]
    invcols=[bytes(c.index(i) for i in range(60)) for _,c in actions]
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    bodies={};stabs={};known={};domains={}
    for folder in bundles(r['stage']):
        parent=folder.parent
        for label,rec in json.loads((folder/'manifest.json').read_text()).items():
            n=int(label);rawbody=bytes.fromhex(rec['body'])
            low,ties=body_keys(rawbody,actions)
            require(low.hex()==next(b['body'] for b in r['bodies'] if b['source']==n),'body')
            bodies[n]=low;_,stabs[n]=body_keys(low,actions);known[n]={}
            domains[n]={ci[corner_key(c,stabs[n],actions)[0]] for c in corners}
            def add(i,w):
                ck,_,g=corner_key(corners[i],ties,actions)
                v=tuple(renames[g][x] for x in w);k=ci[ck]
                require(len(v)<=23 and play(ck+low,v) in frames,'seed')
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
                raw=gzip.decompress((folder/f'{label}.txt.gz').read_bytes())
                require(digest(raw)==rec['ledger_sha256'],'ledger')
                for i,w in enumerate(raw.decode().splitlines()[1:]):add(i,decode(w))
    for w in cl['proofs']:
        n,k=w['target'],w['corner'];v=decode(w['scramble'])
        require(k not in known[n] and play(corners[k]+bodies[n],v) in frames and len(v)<=23,'closure')
        known[n][k]=v
    initial=sum(len(domains[n])-len(known[n]) for n in known)
    require(initial==cl['remaining'],'initial')
    incoming={n:[] for n in known}
    for n,d,m,a,g in rt['paths']:
        incoming[d].append((n,m,a,g))
    def undo(c,g):
        p,_=actions[g];out=bytearray(24)
        for j in range(24):out[p[j]]=invcols[g][c[j]]
        return bytes(out)
    proofs=[];rounds=[]
    while True:
        offers={}
        for d in known:
            for k in sorted(domains[d]-set(known[d])):
                for n,m,a,g in incoming[d]:
                    for h in stabs[d]:
                        c=undo(undo(corners[k],h),g)
                        c=bytes(c[j] for j in moves[a^8][:24])
                        c=bytes(c[j] for j in moves[m^8][:24])
                        i=ci[c]
                        if i not in known[n]:continue
                        v=simplify_any(m,known[n][i])
                        if v is None:continue
                        v=simplify_any(a,v)
                        if v is None:continue
                        v=tuple(renames[h][renames[g][x]] for x in v)
                        key=(d,k)
                        if key not in offers or (len(v),v)<(len(offers[key][0]),offers[key][0]):
                            offers[key]=(v,n,i,m,a,g,h)
        if not offers:break
        rounds.append(len(offers))
        for (d,k),(v,n,i,m,a,g,h) in sorted(offers.items()):
            require(len(v)<=23 and play(corners[k]+bodies[d],v) in frames,'transfer replay')
            proofs.append(dict(round=len(rounds),target=d,corner=k,source=n,source_corner=i,
                moves=[m,a],first_action=g,stabilizer_action=h,scramble=encode(v)))
        for (d,k),(v,*_) in offers.items():known[d][k]=v
    remaining=sum(len(domains[n])-len(known[n]) for n in known)
    require(initial-len(proofs)==remaining,'total')
    result=dict(report_sha256=digest(report.read_bytes()),closure_sha256=digest(closure.read_bytes()),
                routes_sha256=digest(routes.read_bytes()),initial_missing=initial,rounds=rounds,
                additional_targets=len(proofs),remaining=remaining,proofs=proofs,
                seconds=round(time.monotonic()-t,3),
                scope='Conditional on frozen pre-direct seeds and 50 assumed complete families; '
                      'two sequential prefix transfers only. No global coverage claim.')
    with output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print({k:v for k,v in result.items() if k!='proofs'})
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for x in ('report','closure','routes','output'):p.add_argument(x,type=Path)
    a=p.parse_args();run(a.report,a.closure,a.routes,a.output)
