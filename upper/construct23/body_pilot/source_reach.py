"""Check whether nearby certified bodies can supply additional transfer routes."""
import argparse,json,sys,time
from pathlib import Path
from operator import itemgetter
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves
from neighbor_seeds import ACTIONS
from neighbor_transfer import body_image
from prepare import table

def main(folder,depth):
    assert 1<=depth<=4
    tick=__import__('time').monotonic()
    prior=HERE.parent/'residual23/local-bundle-manifest.json'
    bodies={k:bytes.fromhex(v['body']) for k,v in json.loads(prior.read_text()).items()}
    bodies['6576']=table('bodies.tsv')[6576]
    index={}
    for k,b in bodies.items():
        for p,c in ACTIONS:
            index.setdefault(body_image(b,p,c),set()).add(k)
    start=bytes.fromhex(json.loads((folder/'selection.json').read_text())['selected_body'])
    getters=[itemgetter(*(j-24 for j in m[24:])) for m in moves]
    counts=Counter(); owners=set()
    def walk(b,w):
        if b in index:
            for k in index[b]:
                counts[len(w),k]+=1;owners.add(k)
        if len(w)<depth:
            for m,get in enumerate(getters):
                if not w or w[-1]%8!=m%8:walk(bytes(get(b)),w+(m,))
    walk(start,())
    print(json.dumps(dict(depth=depth,source_bodies=len(bodies),owners=sorted(owners),
        paths=[dict(depth=d,owner=k,count=n) for (d,k),n in sorted(counts.items())],
        seconds=round(time.monotonic()-tick,3),
        scope='Oriented body matches to the frozen full-body bundle and 6576, modulo project symmetry.'),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--depth',type=int,default=4)
    a=p.parse_args();main(a.folder,a.depth)
