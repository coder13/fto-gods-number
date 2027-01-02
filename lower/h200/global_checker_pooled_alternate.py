"""Test alternate one-turn transfers into pooled pre-direct gaps.

All source families are already certified. This is a retrospective experiment:
source dependencies can be later than the destination's original direct solve.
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

def expected_gaps(report,stage):
    p=ROOT/'lower/h200/results'/f'global-checker-pooled-predirect{stage}.json'
    r=json.loads(p.read_text())
    require(r['report_sha256']==digest(report.read_bytes()),'pre-direct report binding')
    return r['completed_targets']-r['previously_available']

def run(report, output):
    sys.path.insert(0,str(PILOT))
    from wave_neighbor_cover import bundles
    from neighbor_transfer import simplify_any
    start=time.monotonic()
    r=json.loads(report.read_text())
    rows={b['source']:b for b in r['bodies']}
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    renames=[tuple(rename(p,range(16))) for p,_ in group_actions()]
    corners=sorted(corner_tree())
    ci={c:i for i,c in enumerate(corners)}
    sources=[]; gaps={}; targets={}; source_hashes={}
    for folder in bundles(r['stage']):
        parent=folder.parent
        for label,rec in json.loads((folder/'manifest.json').read_text()).items():
            n=int(label);body=bytes.fromhex(rec['body'])
            raw=gzip.decompress((folder/f'{label}.txt.gz').read_bytes())
            require(digest(raw)==rec['ledger_sha256'],'source hash')
            lines=raw.decode().splitlines()
            require(lines[0]=='FTO1 '+body.hex() and len(lines)==11521,'source shape')
            words=[tuple(int(c,16) for c in w) if w!='-' else () for w in lines[1:]]
            sources.append((n,body,words))
            low,ties=body_keys(body,actions)
            require(low.hex()==rows[n]['body'],'target body binding')
            if not (parent/'selection.json').exists() or not (parent/'transferred.tsv').exists():
                continue
            occupied=set()
            for line in (parent/'transferred.tsv').read_text().splitlines():
                i,w=line.split();i=int(i)
                word=tuple(int(c,16) for c in w) if w!='-' else ()
                require(play(corners[i]+body,word) in frames and len(word)<=23,'transfer replay')
                occupied.add(ci[corner_key(corners[i],ties,actions)[0]])
            by_hash={digest(c+body):i for i,c in enumerate(corners)}
            if (parent/'prefill.tsv').exists():
                for line in (parent/'prefill.tsv').read_text().splitlines():
                    h,w=line.split();i=by_hash[h]
                    word=tuple(int(c,16) for c in w) if w!='-' else ()
                    require(play(corners[i]+body,word) in frames and len(word)<=23,'prefill replay')
                    occupied.add(ci[corner_key(corners[i],ties,actions)[0]])
            all_ids={ci[corner_key(c,ties,actions)[0]] for c in corners}
            missing=all_ids-occupied
            gaps[low]=(n,missing)
            _,stab=body_keys(low,actions)
            targets[low]=stab
    initial=sum(len(v[1]) for v in gaps.values())
    require(initial==expected_gaps(report,r['stage']),'pre-direct gap count')
    found={}; routes=0
    for sn,body,words in sources:
        for m in range(16):
            moved=play(bytes(24)+body,(m,))[24:]
            low,ties=body_keys(moved,actions)
            if low not in gaps or not gaps[low][1]:continue
            tn,missing=gaps[low]
            if sn==tn:continue
            g=ties[0];p,c=actions[g]
            # Move corners to target body coordinates, then minimize by its stabilizer.
            mget=moves[m]
            routes+=1
            for i,(corner,w) in enumerate(zip(corners,words)):
                v=simplify_any(m,w)
                if v is None:continue
                after=bytes(c[bytes(corner[j] for j in mget[:24])[j]] for j in p[:24])
                ck,_,h=corner_key(after,targets[low],actions)
                k=ci[ck]
                if k not in missing:continue
                word=tuple(renames[h][renames[g][x]] for x in v)
                require(len(word)<=23 and play(ck+low,word) in frames,'alternate replay')
                found[tn,k]=(sn,m,i,g,h,''.join(format(x,'x') for x in word) or '-')
                missing.remove(k)
    remaining=sum(len(v[1]) for v in gaps.values())
    result=dict(report_sha256=digest(report.read_bytes()),initial_missing=initial,
        alternate_routes=routes,additional_targets=len(found),remaining=remaining,
        seconds=round(time.monotonic()-start,3),
        scope='Retrospective transfer from any certified pooled source; native replay. '
              'Not chronological novelty or a global coverage claim.',
        witnesses=[dict(target=n,corner=k,source=v[0],move=v[1],source_corner=v[2],
                        first_action=v[3],stabilizer_action=v[4],scramble=v[5])
                   for (n,k),v in sorted(found.items())])
    with output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print({k:v for k,v in result.items() if k!='witnesses'})

def audit(report, evidence):
    sys.path.insert(0,str(PILOT))
    from wave_neighbor_cover import bundles
    from neighbor_transfer import simplify_any
    from extend23 import check
    from extend_gaps import transform
    r=json.loads(report.read_text()); e=json.loads(evidence.read_text())
    require(e['report_sha256']==digest(report.read_bytes()),'report binding')
    rows={b['source']:bytes.fromhex(b['body']) for b in r['bodies']}
    actions=list(group_actions())
    corners=sorted(corner_tree())
    needed={w['source'] for w in e['witnesses']}; sources={}
    for folder in bundles(r['stage']):
        for label,rec in json.loads((folder/'manifest.json').read_text()).items():
            n=int(label)
            if n not in needed:continue
            raw=gzip.decompress((folder/f'{label}.txt.gz').read_bytes())
            require(digest(raw)==rec['ledger_sha256'],'source hash')
            lines=raw.decode().splitlines()
            sources[n]=(bytes.fromhex(rec['body']),lines[1:])
    require(set(sources)==needed,'missing source')
    seen=set()
    for w in e['witnesses']:
        n,k=w['target'],w['corner']
        require((n,k) not in seen,'duplicate target');seen.add((n,k))
        body,lines=sources[w['source']]; i=w['source_corner']
        source=corners[i]+body
        original=tuple(int(c,16) for c in lines[i]) if lines[i]!='-' else ()
        require(play(source,original) in frames and len(original)<=23,'source replay')
        v=simplify_any(w['move'],original)
        require(v is not None,'transfer failed')
        moved=play(source,(w['move'],))
        p,c=actions[w['first_action']]; moved=transform(moved,p,c)
        v=tuple(rename(p,range(16))[x] for x in v)
        p,c=actions[w['stabilizer_action']]; moved=transform(moved,p,c)
        v=tuple(rename(p,range(16))[x] for x in v)
        target=corners[k]+rows[n]
        encoded=''.join(format(x,'x') for x in v) or '-'
        require(moved==target and encoded==w['scramble'] and len(v)<=23 and
                play(target,v) in frames,'binding')
        check(target,v)
    require(len(seen)==e['additional_targets'] and
            e['initial_missing']-len(seen)==e['remaining'],'totals')
    return dict(witnesses=len(seen),evidence_sha256=digest(evidence.read_bytes()),
                report_sha256=e['report_sha256'],
                scope='Independent native and geometric replay of retrospective transfers.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('report',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--audit',action='store_true');a=p.parse_args()
    if a.audit:print(json.dumps(audit(a.report,a.output),indent=2))
    else:run(a.report,a.output)
