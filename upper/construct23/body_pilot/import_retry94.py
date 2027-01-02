"""Reconcile a bounded retry against its frozen full-state source plan."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;TOP=HERE.parent;ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from extend23 import check
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=HERE/'near-wave94';src=HERE/'near-wave92'
    sel=json.loads((p/'selection.json').read_text())
    assert sha((src/'partial-audit.json').read_bytes())==sel['source_sha256']
    assert sha((p/'targets.tsv').read_bytes())==sel['targets_sha256']
    plan=json.loads((src/'plan.json').read_text())
    bodies={r['row']:bytes.fromhex(r['body']) for r in plan['rows']}
    corners=sorted(corner_tree())
    lookup={sha(corners[i]+bodies[r['row']]):(r['row'],i)
            for r in sel['rows'] for i in r['missing']}
    targets=dict(l.split() for l in (p/'targets.tsv').read_text().splitlines())
    assert lookup.keys()==targets.keys()
    hits=[];seen=set()
    for l in (p/'direct-30s.tsv').read_text().splitlines():
        k,w=l.split();assert k in lookup and k not in seen;seen.add(k)
        r,i=lookup[k];s=corners[i]+bodies[r];v=tuple(int(c,16) for c in w)
        assert s.hex()==targets[k] and len(v)<=23 and play(s,v) in frames
        check(s,v);hits.append((r,i,w))
    out=TOP/'round94_hits.tsv'
    raw=''.join(f'{r}\t{i}\t{w}\n' for r,i,w in sorted(hits))
    if out.exists():assert out.read_text()==raw
    else:out.write_text(raw)
    report=dict(verified=len(hits),unknown=[lookup[k] for k in sorted(lookup.keys()-seen)],
                scope='Bounded 30-second retry, positive witnesses only.')
    (p/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
if __name__=='__main__':main()
