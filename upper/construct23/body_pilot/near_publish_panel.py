"""Publish verified positives from a frozen indexed panel as compact receipts."""
from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from extend23 import check
from finalize import canonical

def sha(b):return hashlib.sha256(b).hexdigest()
def main(panel,n,depth=3):
    plan=json.loads((panel/'plan.json').read_text())
    assert plan['round']==n
    assert sha((panel/'targets.tsv').read_bytes())==plan['targets_sha256']
    targets=dict(l.split() for l in (panel/'targets.tsv').read_text().splitlines())
    words=dict(l.split() for l in (panel/'prefill-indexed.tsv').read_text().splitlines())
    corners=sorted(corner_tree()); records=[];orbits=set()
    for rec in plan['rows']:
        r=rec['row'];b=bytes.fromhex(rec['body'])
        for i in rec['pending']:
            s=corners[i]+b;k=sha(s)
            if k not in words:continue
            assert targets[k]==s.hex()
            w=words[k];v=tuple(int(c,16) for c in w)
            assert len(v)<=23 and play(s,v) in frames
            check(s,v)
            orbit=canonical(s);assert orbit not in orbits;orbits.add(orbit)
            records.append((r,i,w))
    assert len(records)==len(words)
    out=TOP/f'round{n}_hits.tsv'
    text=''.join(f'{r}\t{i}\t{w}\n' for r,i,w in sorted(records))
    if out.exists():assert out.read_text()==text
    else:out.write_text(text)
    report=dict(round=n,targets=len(targets),target_sha256=plan['targets_sha256'],
        positives=len(records),distinct_full_state_orbits=len(orbits),rows=len({r for r,i,w in records}),
        depth=depth,source_families=130,scope='Indexed targets and pinned source receipts only.')
    (HERE/f'near-panel{n}-audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 3)
