"""Exercise the unmerged family worker on one side of every shallow edge pair."""
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from extend23 import check, representative
from global_pair_test import edge, edge_key
from model import frames, solved, play, require, undo, tables
from neighbor_seeds import canonical
from run import parse, ways
from six_inverse_count import inverse


def endpoints(body, frame, scramble, depth):
    """Worker input is a solution for x. It is simultaneously a scramble for y."""
    require(0<=frame<12 and len(scramble)<=depth,'invalid frame or length')
    reverse=undo(scramble)
    x=play(frames[frame],reverse)
    y=play(solved,scramble)
    require(x[24:]==body and edge_key(edge(y))==edge_key(inverse(edge(x))),'pair mismatch')
    check(x,scramble,depth)
    check(y,reverse,depth)
    return x,y


def worker(binary,model,root,body,depth):
    root.write_bytes(bytes(i-24 for i in body))
    args=[binary,model,root,str(depth),'0',str(depth),'1','256','0']
    lines=subprocess.check_output(args,input='0\n',text=True,stderr=subprocess.PIPE).splitlines()
    expected=ways(-1,depth)
    require(lines[0]==f'begin 0 0 {expected} {expected}','incomplete opening range')
    footer=lines[-1].split()
    require(footer[:2]==['done','0'] and int(footer[2])==len(lines)-2,'worker count')
    for line in lines[1:-1]:
        kind,f,w=line.split()
        require(kind=='hit','expected unmerged successes')
        yield endpoints(body,int(f),parse(w),depth)


def test(depth=4):
    # Generate every reachable body independently and reduce by full symmetry.
    universe=set()
    for d in range(depth+1):
        for u in product(range(16),repeat=d):
            universe.add(representative(play(solved,u))[0])
    bodies={canonical(x[24:])[0] for x in universe}
    keep=[b for b in sorted(bodies) if edge_key(edge(solved[:24]+b))<=edge_key(inverse(edge(solved[:24]+b)))]
    seen=set()
    direct=set()
    with TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        binary=tmp/'engine'
        source=Path(__file__).with_name('engine.cu')
        subprocess.run(['c++','-x','c++','-std=c++17','-O3',source,'-o',binary],check=True)
        (tmp/'model').write_bytes(tables())
        for b in keep:
            for x,y in worker(binary,tmp/'model',tmp/'root',b,depth):
                a=representative(x)[0]
                seen.update((a,representative(y)[0]))
                direct.add(a)
    require(seen==universe and direct<seen and len(keep)<len(bodies),'pair differential')
    print('depth',depth,'bodies',len(bodies),'scanned',len(keep),'forward orbits',len(direct),
          'both',len(seen),'unrestricted',len(universe))


if __name__=='__main__':test()
