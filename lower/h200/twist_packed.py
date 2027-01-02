"""Exact quotient layers for the six-corner twist on a small CPU machine."""
import argparse
import io
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from model import corner_tree,frames,group_actions,identity,moves,play,require,solved,step,undo
from pair_minimum import write_actions
from twist_ball import D,ball,key
from run import parse

HERE=Path(__file__).resolve().parent
ALPHABETS=((36,37,38,41),(39,40,42,43))


def model(tmp):
    exe=tmp/'edges'
    subprocess.run(['c++','-std=c++17','-O3',HERE/'pair_minimum.cpp','-o',exe],check=True)
    t=io.StringIO()
    write_actions(t)
    raw=subprocess.check_output([exe,'--edge-census'],input=t.getvalue().encode())
    edges=[(bytes(int(x,16)+24 for x in e),int(h))
           for e,h in (line.split() for line in raw.decode().splitlines())]
    require(len(edges)==416888 and sum(576//h for e,h in edges)==239500800,'edge mass')
    cs=sorted(corner_tree())
    acts=group_actions()
    require(all(key(x)==key(solved) for x in frames),'frame orbit')
    pivot=play(solved,parse('0579e38d9cf9'))
    left=play(pivot,[3,6])
    right=step(step(left,D),moves[4])
    with (tmp/'model').open('wb') as f:
        for b in [solved,D,*moves,identity,*cs]: f.write(b)
        for p,c in acts: f.write(p+c)
        for e,h in edges: f.write(e+bytes([h]))
        for x in (solved,pivot,left,right):f.write(key(x))
    return edges,cs


def decode(e,val,edges,cs):
    b=bytes(ALPHABETS[solved[j] in ALPHABETS[1]][(val>>(2*(59-j)))&3] for j in range(36,60))
    return cs[val>>48]+edges[e][0]+b


def trace(x,path):
    w=[]
    require(key(x)==path[0],'pivot')
    for y in path[1:]:
        m=next(i for i,t in enumerate(moves) if key(step(x,t))==y)
        x=step(x,moves[m])
        w.append(m)
    require(x in frames,'parent root')
    return x,w


def recover(tmp,edges,cs,depth):
    from twist_meet import check
    rows=[]
    for line in (tmp/'matches').read_text().splitlines():
        a=list(map(int,line.split()))
        require(len(a)==2*(depth+1),'path length')
        rows.append([decode(i,v,edges,cs) for i,v in zip(a[::2],a[1::2])])
    require(rows and len(rows)%2==0,'match pairs')
    for first,second in zip(rows[::2],rows[1::2]):
        x=first[0]
        f,a=trace(x,first)
        _,b=trace(step(x,D),second)
        p,c=next((p,c) for p,c in group_actions() if step(c,step(f,p))==solved)
        rename=[next(i for i,n in enumerate(moves) if step(m,p)==step(p,n)) for m in moves]
        check([rename[m] for m in [*undo(a),*b]],2*depth)


def compare(tmp,edges,cs):
    expected,sizes=ball(5)
    data=(tmp/'small').read_bytes()
    require(len(data)==12*sum(sizes),'packed dump size')
    actual=set()
    for i in range(0,len(data),12):
        e=int.from_bytes(data[i:i+4],'little')
        val=int.from_bytes(data[i+4:i+12],'little')
        actual.add(decode(e,val,edges,cs))
    require(actual==expected,'radius-five full row mismatch')
    print('verified 10131 decoded orbit representatives against Python',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--radius',type=int,choices=range(5,10),default=7)
    p.add_argument('--threads',type=int,choices=range(1,9),default=3)
    p.add_argument('--even-next',action='store_true',help='Check through 2r+2 by one more streaming expansion')
    p.add_argument('--both',action='store_true',help='also check all unoriented probes')
    p.add_argument('--bridge',action='store_true',help='stream one and two extra turns per half through 2r+4')
    p.add_argument('--scalar',action='store_true',help='use portable centre tables even on ARM64')
    a=p.parse_args()
    if a.bridge and a.radius>8:p.error('bridge is limited to radius eight')
    with TemporaryDirectory() as td:
        tmp=Path(td)
        edges,cs=model(tmp)
        exe=tmp/'packed'
        subprocess.run(['c++','-std=c++17','-O3','-march=native','-pthread',*(['-DTWIST_SCALAR'] if a.scalar else []),HERE/'twist_packed.cpp','-o',exe],check=True)
        subprocess.run([exe,str(a.radius),str(a.threads),str(int(a.even_next)),str(int(a.both)),str(int(a.bridge))],cwd=tmp,check=True)
        compare(tmp,edges,cs)
        if (tmp/'matches').exists():recover(tmp,edges,cs,a.radius+1)


if __name__=='__main__': main()
