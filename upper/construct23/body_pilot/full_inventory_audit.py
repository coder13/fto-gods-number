"""Reconcile local body experiments against the full 3,213-body inventory.

The older local audits compared only a narrower pinned inventory. A body
match here means all its states were already in the complete-body list.
"""
import gzip,hashlib,json,sys,time
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from finalize import canonical,body_actions
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from model import corner_tree

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    tick=time.monotonic()
    files=[ROOT/'lower/h200/results/global-return-completed.tsv',
           ROOT/'lower/h200/results/family-wave/seams-additional.txt']
    prior={};digests={}
    for f in files:
        raw=f.read_bytes();digests[str(f.relative_to(ROOT))]=sha(raw)
        for line in raw.decode().splitlines():
            key=body_actions(bytes.fromhex(line.split()[0]))[0]
            prior[key]=f.name
    bundle=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    source_overlap=sum(body_actions(bytes.fromhex(r['body']))[0] in prior for r in bundle.values())
    groups={}
    groups['body6576']=[('6576',bytes.fromhex(gzip.decompress((HERE/'body6576/ledger.txt.gz').read_bytes()).decode().splitlines()[0].split()[1]),set(range(11520)))]
    neighbors=[HERE/'neighbor6576-prefix5']+[HERE/f'neighbor-rank{i}' for i in (1,2,3)]
    def partial(p):
        body=bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body'])
        ids={int(l.split()[0]) for l in (p/'words.tsv').read_text().splitlines()}
        return p.name,body,ids
    groups['neighbors']=[partial(p) for p in neighbors]
    name,b,ids=partial(HERE/'heldout204')
    ids.update(int(l.split()[0]) for l in (HERE/'heldout204/supplement-d4/words.tsv').read_text().splitlines())
    groups['heldout']=[(name,b,ids)]
    groups['multi']=[partial(HERE/'multi-parent-run')]
    groups['one_turn']=[partial(p) for p in sorted((HERE/'closure-six').glob('[0-5]'))]
    groups['two_entry']=[partial(p) for d in ('two-entry-seven','two-entry-finished') for p in sorted((HERE/d).iterdir()) if p.is_dir()]
    near=json.loads((HERE/'two-entry-masks/manifest.json').read_text())['candidates']
    near_prior=sum(body_actions(bytes.fromhex(r['body']))[0] in prior for r in near)
    residual=HERE.parent/'residual23'
    indexed={bytes.fromhex(l) for l in gzip.decompress((residual/'local-indexed.tsv.gz').read_bytes()).decode().splitlines()}
    panels=set()
    for n in ('targets.tsv','fresh/targets.tsv','independent/targets.tsv'):
        panels.update(canonical(bytes.fromhex(l.split()[1])) for l in (residual/n).read_text().splitlines())
    global_keys=set(json.loads(gzip.decompress((residual/'fresh/target11-manifest.json.gz').read_bytes()))['universe'])
    corners=sorted(corner_tree());seen=set();results={}
    gaprows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    gapindex={body_actions(bytes.fromhex(r[0]))[0]:i for i,r in enumerate(gaprows)}
    hitsets={}
    for path in HERE.parent.glob('*.tsv'):
        if path.name not in ('wave_direct.tsv','wave_gaps.tsv','extend_gaps.tsv') and not path.name.endswith('_hits.tsv'):continue
        for line in path.open():
            a=line.split();hitsets.setdefault(int(a[0]),set()).add(int(a[1]))
    bundlekeys={body_actions(bytes.fromhex(v['body']))[0] for v in bundle.values()}
    for group,rows in groups.items():
        already=0;unique=set();details=[]
        for name,b,ids in rows:
            key=body_actions(b)[0]
            if key in prior or key in bundlekeys:
                already+=1;details.append(dict(name=name,prior=prior.get(key,'local_bundle'),new_orbits=0));continue
            keys={canonical(corners[i]+b) for i in ids}
            # Earlier local experiments can cover the same body.
            fresh=keys-seen-indexed-panels
            baseline=0;gaprow=gapindex.get(key)
            if gaprow is not None:
                row=gaprows[gaprow];rb=bytes.fromhex(row[0])
                pending=set(map(int,row[3:]))-hitsets.get(gaprow,set())
                allowed={canonical(corners[i]+rb) for i in pending}
                baseline=len(fresh-allowed);fresh &= allowed
            gh=sum(sha(min(transform(s,p,c) for p,c in ACTIONS)) in global_keys for s in fresh)
            details.append(dict(name=name,prior=None,orbits=len(keys),local_frozen_overlap=len(keys)-len(fresh),
                global_overlap=gh,gap_baseline_overlap=baseline,gap_row=gaprow,new_orbits=len(fresh)-gh))
            unique.update(keys);seen.update(keys)
        results[group]=dict(bodies=len(rows),already_complete_bodies=already,details=details,
            new_orbits=sum(d['new_orbits'] for d in details))
    result=dict(inventory_sha256=digests,complete_body_orbits=len(prior),
        local_source_bodies_already_complete=source_overlap,near_candidates_already_complete=near_prior,
        near_candidates=len(near),groups=results,
        scope='Upper bound on novelty relative to complete-body inventories, the pinned gap baseline and listed hits, residual indexed, panels and Global universe. Bodies absent from the gap index may have other coverage. Inventory completion is an input assumption; live inventories excluded.',
        seconds=round(time.monotonic()-tick,3))
    (HERE/'full-inventory-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='groups'},indent=2))
    for k,v in results.items():print(k,v['bodies'],v['already_complete_bodies'],v['new_orbits'])
if __name__=='__main__':main()
