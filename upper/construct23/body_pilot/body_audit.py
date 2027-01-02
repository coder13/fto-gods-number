"""Audit complete-body receipts and overlap against the pinned earlier inventories."""
import gzip,hashlib,json,sys,time
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent),str(HERE.parent/'residual23'),str(HERE.parents[2]/'lower/h200')]
from finalize import canonical,body_actions
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from model import corner_tree,play,frames
from extend23 import check
def sha(s):return hashlib.sha256(s).hexdigest()
def read(p):return dict(l.split() for l in p.read_text().splitlines())
def main():
    start=time.monotonic()
    p=HERE/'body6576'; prior=HERE.parent/'residual23'
    targets=read(p/'targets.tsv')
    stages=('reused.tsv','words.tsv','retry15.tsv','retry90.tsv','retry300.tsv')
    words={};counts={}
    for name in stages:
        bank=read(p/name)
        assert not words.keys() & bank.keys()
        words.update(bank);counts[name]=len(bank)
    assert targets.keys()==words.keys() and len(targets)==11520
    states=[]
    for k,w in words.items():
        s=bytes.fromhex(targets[k]);v=tuple(int(c,16) for c in w)
        assert sha(s)==k and len(v)<=23 and play(s,v) in frames
        check(s,v)
        states.append(s)
    keys={canonical(s) for s in states}
    assert len(keys)==11520
    indexed={bytes.fromhex(l) for l in gzip.decompress((prior/'local-indexed.tsv.gz').read_bytes()).decode().splitlines()}
    panels=set()
    for name in ('targets.tsv','fresh/targets.tsv','independent/targets.tsv'):
        panels.update(canonical(bytes.fromhex(s)) for s in read(prior/name).values())
    bundle=json.loads((prior/'local-bundle-manifest.json').read_text())
    bodies={body_actions(bytes.fromhex(v['body']))[0] for v in bundle.values()}
    corners=set(corner_tree())
    global_keys=set(json.loads(gzip.decompress((prior/'fresh/target11-manifest.json.gz').read_bytes()))['universe'])
    global_overlap=sum(sha(min(transform(s,p,c) for p,c in ACTIONS)) in global_keys for s in states)
    result=dict(body=6576,positions=len(states),distinct_full_state_orbits=len(keys),
        stages=counts,lengths=dict(sorted(Counter(map(len,words.values())).items())),
        overlap_frozen_index=len(keys&indexed),overlap_frozen_panels=len(keys&panels),
        overlap_frozen_complete_bodies=sum(s[24:] in bodies and s[:24] in corners for s in keys),
        overlap_frozen_global_universe=global_overlap,ledger_sha256=sha(gzip.decompress((p/'ledger.txt.gz').read_bytes())),
        scope='Only the pinned residual23 inventories; other unmaterialized coverage is not subtracted.',
        audit_seconds=round(time.monotonic()-start,3))
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':main()
