"""Check a restricted symmetric word construction for the six-corner twist."""
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess
from model import play,solved,step,frames,moves,identity,allow,require,stabilizer
from run import parse

TWIST=bytes.fromhex('020600040507010307020401060503000207050601040003')+solved[24:]


def find(limit):
    actions=[]
    for p,c in stabilizer('-')[0]:
        inv=bytes(p.index(i) for i in identity)
        rename=[moves.index(step(p,step(m,inv))) for m in moves]
        for d in (2,3,4,5):
            a=identity
            for _ in range(d): a=step(a,p)
            if a==identity: actions.append([*p,d,*rename])
    data=[TWIST,*moves,*frames,[len(actions)],*actions,allow,[limit]]
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'twist'
        subprocess.run(['c++','-std=c++17','-O3',str(Path(__file__).with_suffix('.cpp')),'-o',exe],check=True)
        hit=subprocess.check_output([exe],input='\n'.join(' '.join(map(str,row)) for row in data)+'\n',text=True).strip()
    if hit:
        w=parse(hit)
        require(len(w)<=23 and play(TWIST,w) in frames,'bad solution')
        print('verified',hit,len(w))
    else: print('unresolved')


if __name__=='__main__':
    find(7)
