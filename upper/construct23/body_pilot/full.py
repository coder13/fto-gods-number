"""Prepare the first preselected body, reusing the 64 calibration receipts."""
from pathlib import Path
import hashlib
import sys
from prepare import table
HERE=Path(__file__).resolve().parent

def sha(s): return hashlib.sha256(s).hexdigest()
def main(out):
    out.mkdir(parents=True,exist_ok=False)
    body=int((HERE/'calibration/bodies.tsv').read_text().split()[0])
    bodies=table('bodies.tsv'); corners=table('corners.tsv')
    prior={}
    for name in ('words.tsv','retry.tsv'):
        prior.update(dict(l.split() for l in (HERE/'calibration'/name).read_text().splitlines()))
    order=sorted(corners,key=lambda i:sha(f'corner-pilot-v1:{i}'.encode()))
    targets={sha(corners[c]+bodies[body]):corners[c]+bodies[body] for c in order}
    assert len(targets)==11520
    assert len(targets.keys() & prior.keys())==64
    (out/'targets.tsv').write_text(''.join(f'{k}\t{s.hex()}\n' for k,s in targets.items()))
    (out/'pending.tsv').write_text(''.join(f'{k}\t{s.hex()}\n' for k,s in targets.items() if k not in prior))
    (out/'reused.tsv').write_text(''.join(f'{k}\t{prior[k]}\n' for k in targets if k in prior))
    print('body',body,'targets',len(targets),'reused',64,'pending',len(targets)-64)
if __name__=='__main__': main(Path(sys.argv[1]))
