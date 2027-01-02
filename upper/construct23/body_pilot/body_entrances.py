"""Count short entrances from the selected neighbor back to the source body."""
import argparse,json,sys,time
from pathlib import Path
from operator import itemgetter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves,identity,play
from prepare import table

def main(folder,depth):
    assert 1<=depth<=6
    start=bytes.fromhex(json.loads((folder/'selection.json').read_text())['selected_body'])
    goal=table('bodies.tsv')[6576]
    getters=[itemgetter(*(j-24 for j in m[24:])) for m in moves]
    counts=[0]*(depth+1); actions=set();tick=time.monotonic()
    def walk(b,w):
        if b==goal:
            counts[len(w)]+=1
            actions.add(play(identity,w)[:24])
        if len(w)<depth:
            for m,get in enumerate(getters):
                if not w or w[-1]%8!=m%8:walk(bytes(get(b)),w+(m,))
    walk(start,())
    print(json.dumps(dict(depth=depth,entrances_by_length=counts,
        distinct_corner_site_actions=len(actions),seconds=round(time.monotonic()-tick,3),
        scope='Exact oriented body match, no symmetry transport; same-face consecutive moves omitted.'),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--depth',type=int,default=5)
    a=p.parse_args();main(a.folder,a.depth)
