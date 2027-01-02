"""Search for square blocks. Positive-only, replay on native model."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from twist_blocks import TWIST, moves, step, solved, identity, stabilizer, allow, frames, play, parse, require


def main():
    t=bytes(i^2 if i<24 else i for i in identity)
    require(step(solved,t)==TWIST,'twist model')
    from model import rotations,corner_tree,parity
    import sys
    require(rotations[0]==identity,"frame")
    extra='--extra' in sys.argv
    actions=[]
    for p,c in stabilizer('-')[0]:
        inv=bytes(p.index(i) for i in identity)
        actions.append((p,[moves.index(step(p,step(m,inv))) for m in moves]))
    permutations={solved[:24]:identity}
    for r,v in corner_tree().items():
        if v:permutations[r]=play(permutations[v[0]],v[1])
    seen={identity}
    data=[]
    for p,ren in sorted(actions,key=lambda a:sum(x==y for x,y in zip(identity,a[0]))):
        if p in seen:continue
        for q,f in actions:
            if f[0]==0:
                inv=bytes(q.index(i) for i in identity)
                seen.add(step(q,step(p,inv)))
        require(step(p,p) in rotations,'square frame')
        if '--order4' in sys.argv and step(p,p)==identity:continue
        if not extra and not parity(p[24:36]):continue
        roots=[]
        goals={r[:24]:i for i,r in enumerate(frames)}
        if extra:goals={step(solved,moves[0])[:24]:0}
        for x in permutations.values():
            a=step(x,p)
            r=step(TWIST,step(a,a))[:24]
            if r in goals:roots.extend([*x,goals[r]])
        if roots:data.append([*p,*ren,len(roots)//61,*roots])
    rows=[solved,TWIST,*moves,*rotations,allow,[len(data)],*data]
    with TemporaryDirectory(dir=Path(__file__).parent,prefix='twist_alt_') as tmp:
        exe=Path(tmp)/'twist_alt'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_name('twist_alt_extra.cpp' if extra else 'twist_alt_square.cpp')),'-o',exe],check=True)
        text=subprocess.check_output([exe],input='\n'.join(' '.join(map(str,row)) for row in rows)+'\n',text=True).strip()
    if text:
        w=parse(text)
        require(len(w)<=23 and play(TWIST,w) in frames,'bad solution')
        print('verified',text,len(w))
    else:print('unresolved')


if __name__=='__main__':
    main()
