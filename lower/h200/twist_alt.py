"""Search for conjugate inverse blocks. Positive-only, replay on native model."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from twist_blocks import TWIST, moves, step, solved, identity, stabilizer, allow, frames, play, parse, require


def main():
    t=bytes(i^2 if i<24 else i for i in identity)
    require(step(solved,t)==TWIST,'twist model')
    actions=[]
    for p,c in stabilizer('-')[0]:
        inv=bytes(p.index(i) for i in identity)
        actions.append((p,[moves.index(step(p,step(m,inv))) for m in moves]))
    seen={identity}
    data=[]
    for p,ren in sorted(actions,key=lambda a:sum(x==y for x,y in zip(identity,a[0]))):
        if p in seen:continue
        for q,f in actions:
            if f[0]==0:
                inv=bytes(q.index(i) for i in identity)
                seen.add(step(q,step(p,inv)))
        data.append([*p,*ren])
    rows=[solved,t,*moves,allow,[len(data)],*data]
    with TemporaryDirectory(dir=Path(__file__).parent,prefix='twist_alt_') as tmp:
        exe=Path(tmp)/'twist_alt'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_suffix('.cpp')),'-o',exe],check=True)
        text=subprocess.check_output([exe],input='\n'.join(' '.join(map(str,row)) for row in rows)+'\n',text=True).strip()
    if text:
        w=parse(text)
        require(len(w)<=23 and play(TWIST,w) in frames,'bad solution')
        print('verified',text,len(w))
    else:print('unresolved')


if __name__=='__main__':
    main()
