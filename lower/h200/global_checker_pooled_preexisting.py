"""Count pooled targets already witnessed in each family's pre-direct files.

This is per-family pre-direct availability, not a time-consistent global union:
a transfer may depend on another family in the same pooled inventory.
"""
import argparse
import json
from pathlib import Path
import sys

from global_checker_pooled_schedule import ROOT,PILOT,digest
from global_checker_body_union import body_keys,corner_key
from model import corner_tree,frames,group_actions,play,require

def run(report):
    sys.path.insert(0,str(PILOT))
    from wave_neighbor_cover import bundles
    r=json.loads(report.read_text()); rows={x['source']:x for x in r['bodies']}
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    corners=sorted(corner_tree()); ids={c:i for i,c in enumerate(corners)}
    details=[]; skipped=[]
    for folder in bundles(r['stage']):
        parent=folder.parent
        for label,rec in json.loads((folder/'manifest.json').read_text()).items():
            n=int(label); row=rows[n]
            if not (parent/'selection.json').exists() or not (parent/'transferred.tsv').exists():
                skipped.append(n);continue
            selection=json.loads((parent/'selection.json').read_text())
            body=bytes.fromhex(rec['body'])
            require(selection['selected_body']==body.hex(),'selected body')
            low,ties=body_keys(body,actions)
            require(low.hex()==row['body'],'body mapping')
            transferred={}; prefill={}
            inputs=[parent/'transferred.tsv']
            if (parent/'prefill.tsv').exists():inputs.append(parent/'prefill.tsv')
            for line in inputs[0].read_text().splitlines():
                i,w=line.split();i=int(i)
                require(0<=i<11520 and i not in transferred,'transfer rank')
                transferred[i]=w
            by_hash={digest(c+body):i for i,c in enumerate(corners)}
            if len(inputs)>1:
                for line in inputs[1].read_text().splitlines():
                    h,w=line.split();i=by_hash[h]
                    require(i not in transferred and i not in prefill,'prefill rank')
                    prefill[i]=w
            tkeys=set(); pkeys=set()
            for group,dest in ((transferred,tkeys),(prefill,pkeys)):
                for i,w in group.items():
                    word=tuple(int(c,16) for c in w) if w!='-' else ()
                    require(len(word)<=23 and play(corners[i]+body,word) in frames,
                            'pre-direct witness')
                    ck,_,_=corner_key(corners[i],ties,actions)
                    dest.add(ids[ck])
            require(len(tkeys|pkeys)<=row['targets'],'target count')
            details.append(dict(source=n,transferred_rows=len(transferred),prefill_rows=len(prefill),
                transferred_targets=len(tkeys),prefill_additional_targets=len(pkeys-tkeys),
                previously_available=len(tkeys|pkeys),completed_targets=row['targets'],
                inputs=[dict(path=str(p.relative_to(ROOT)),sha256=digest(p.read_bytes())) for p in inputs]))
    return dict(report_sha256=digest(report.read_bytes()),families_with_inputs=len(details),
        skipped=sorted(skipped),previously_available=sum(d['previously_available'] for d in details),
        completed_targets=sum(d['completed_targets'] for d in details),details=details,
        scope='Per-family transferred and prefill witnesses before direct solving; '
              'not a global chronological novelty count. Native replay only.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('report',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--check',action='store_true');a=p.parse_args()
    r=run(a.report)
    if a.check:require(json.loads(a.output.read_text())==r,'preexisting report')
    else:
        with a.output.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
    print({k:v for k,v in r.items() if k!='details'})
