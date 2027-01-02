"""Search symmetry-related halves joined by an involution at the midpoint.

Let D twist all six corners. It commutes with all turns. For a site/colour
action (p,c) with p^2=c^2=1 write F(x)=c x p D. It sends TWIST to a goal.
If V reaches a fixed point of F from TWIST, following V by the inverse
of its turn-renamed image solves TWIST. For V=A B, the conjugacy equation
on corners and edges becomes A^-1 Z A = B p D B^-1, where Z induces c
on labels of solved corner pieces and edges. Centre colours are tested
on the joined words. With --odd, insert a central turn reversed by p.
With --six, allow 24 turns. This is a restricted positive search only.
"""
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from operator import itemgetter
from model import (allow,corner_tree,frames,group_actions,identity,moves,play,
                   require,rotations,solved,step,undo)
from twist_blocks import TWIST
from run import parse,fmt
from audit_rows import physical_maps,physical_play
from positive import convert,stickers32

D=bytes(i^2 for i in range(24))+identity[24:]


def matrices():
    require(step(solved,D)==TWIST and all(step(D,m)==step(m,D) for m in moves),'central twist')
    pairs=defaultdict(list)
    for p,c in group_actions():
        if step(p,p)!=identity or step(c,c)!=identity: continue
        q=step(p,D)
        get=itemgetter(*q[:24])
        if not any(bytes(get(x)).translate(c+bytes(196))==x for x in corner_tree()): continue
        f=frames.index(step(c,step(solved,p)))
        z=step(rotations[f],p)
        require(step(solved,z)==step(c,solved) and z[24:36]==c[24:36],'colour action')
        pairs[q].append((z,c))
    return pairs


def check(w,limit=23):
    goal=play(TWIST,w)
    require(len(w)<=limit and goal in frames,'native solution')
    y=next(x for p in stickers32.frames() if convert.project(x:=step(stickers32.SOLVED,p))==goal)
    geo=physical_maps()
    start=physical_play(y,undo(w),geo)
    require(convert.project(start)==TWIST and physical_play(start,w,geo)==y,'physical solution')
    print('verified',fmt(w),len(w),'frame',frames.index(goal))


def execute(blocks,tail=5,limit=23):
    data=[*moves,allow,solved,[tail,len(blocks)]]
    for q,rename,depth,mask,pivot,options in blocks:
        data.extend([q,rename,[len(options),depth,mask,len(pivot),*pivot]])
        for z,c in options: data.extend([z,c])
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'twist_meet'
        subprocess.run(['c++','-std=c++17','-O3',str(Path(__file__).with_suffix('.cpp')),'-o',exe],check=True)
        hit=subprocess.check_output([exe],input='\n'.join(' '.join(map(str,row)) for row in data)+'\n',text=True).strip()
    if hit: check(parse(hit),limit)
    else: print('no symmetric midpoint found')


def run(odd=False,six=False):
    pairs=matrices()
    blocks=[(q,options,m) for q,options in pairs.items() for m in (range(16) if odd else [-1])
            if m<0 or step(q,step(moves[m],q))==moves[m^8]]
    jobs=[]
    for q,options,m in sorted(blocks,key=lambda t:len(t[1])):
        p=step(q,D)
        rename=[moves.index(step(p,step(m,p))) for m in moves]
        pivot=[] if m<0 else [m]
        jobs.append((step(play(identity,pivot),q),rename,6,1,pivot,options))
    execute(jobs,6 if six else 5,24 if six else 23)



if __name__=='__main__':
    import sys
    require(not ('--odd' in sys.argv and '--six' in sys.argv),'only even six')
    run('--odd' in sys.argv,'--six' in sys.argv)
