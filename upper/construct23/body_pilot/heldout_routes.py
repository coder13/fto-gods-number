"""Find short routes from held-out target to the pinned complete-body archive."""
import argparse,json,sys,time
from pathlib import Path
from operator import itemgetter
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves,identity,play
from neighbor_seeds import ACTIONS
from neighbor_transfer import body_image

def main(depth):
    assert 1<=depth<=6
    plan=json.loads((HERE/'heldout-plan.json').read_text())
    start=bytes.fromhex(plan['target_body'])
    manifest=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    index={}
    for row,rec in manifest.items():
        body=bytes.fromhex(rec['body'])
        for p,c in ACTIONS:
            index.setdefault(body_image(body,p,c),set()).add(row)
    gets=[itemgetter(*(j-24 for j in m[24:])) for m in moves]
    counts=Counter();actions=set();tick=time.monotonic()
    def visit(b,w):
        for owner in index.get(b,()):
            counts[len(w),owner]+=1
            if owner==str(plan['parent']['row']):actions.add(play(identity,w)[:24])
        if len(w)<depth:
            for m,get in enumerate(gets):
                if not w or w[-1]%8!=m%8:visit(bytes(get(b)),w+(m,))
    visit(start,())
    print(json.dumps(dict(depth=depth,paths=[dict(depth=d,row=r,count=n) for (d,r),n in sorted(counts.items())],
        parent_corner_site_actions=len(actions),seconds=round(time.monotonic()-tick,3),
        scope='Exact oriented body matches to symmetry images of frozen complete-body representatives.'),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--depth',type=int,default=4);main(p.parse_args().depth)
