"""Search order-six target 1136 with eight lifts of one solved ball."""
import argparse
from collections import Counter
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from inverse_six_test import conjugate
from model import (frames,group_actions,identity,require,rotations,
                   solved,step,undo)
from order_six import audit,targets
from run import fmt
from twist_ball import D,key
from twist_packed import decode,model,trace

TARGET=bytes.fromhex('050300060107020407050602030104000507010302060004181a211e1f1d1b221923201c2424242626262929292828282a2a2a2525252727272b2b2b')


def inverse(c):
    return bytes(c.index(i) for i in identity)


def maps():
    d=dict(zip(step(solved,D),TARGET))
    c=bytes(d.get(i,i) for i in identity)
    require(bytes(sorted(c))==identity,'bijection')
    require(all(step(c,step(f,D))==step(TARGET,r) for f,r in zip(frames,rotations)),'frame map')
    require(all(step(D,p)==step(p,D) for p,_ in group_actions()),'central')
    pure={k for p,k in group_actions() if p==identity}
    classes={}
    counts=Counter()
    for i,(p,g) in enumerate(group_actions()):
        # g^-1 F g acts on labels by g^-1 C g, and on sites by D.
        z=step(inverse(g),step(c,g))
        idx=min(step(h,z) for h in pure)
        j,rep=classes.setdefault(idx,(i,z))
        require(step(z,inverse(rep)) in pure,'missing recolouring')
        counts[j]+=1
    require(list(counts)==[0,3,4,5,6,21,25,28] and set(counts.values())=={72},'lift partition')
    zs=[z for _,z in classes.values()]
    # If y = g Z_i x, some Z_j sends y back to x up to an action.
    # The two site toggles cancel since D commutes with every p.
    group=set(group_actions())
    require(all(any((p,step(j,step(h,i))) in group for j in zs)
                for p,h in group for i in zs),'irreversible lift')
    return zs


def answer(tmp,q,colors,edges,cs):
    def path(line):
        a=list(map(int,line.split()))
        require(len(a)%2==0,'odd path encoding')
        return [decode(i,v,edges,cs) for i,v in zip(a[::2],a[1::2])]
    lines=(tmp/'routes').read_text().splitlines()
    require(lines and len(lines)%3==0,'route count')
    for i in range(0,len(lines),3):
        z=colors[int(lines[i])]
        first,second=path(lines[i+1]),path(lines[i+2])
        f,a=trace(first[0],first)
        _,b=trace(step(z,step(first[0],D)),second)
        root=step(z,step(f,D))
        p,_=next((p,c) for p,c in group_actions() if step(c,step(root,p))==TARGET)
        rename=conjugate(p)
        w=[rename[j] for j in [*undo(a),*b]]
        audit(q,[f'1136\t{TARGET.hex()}\t{fmt(w)}'])
        print('replayed 1136',fmt(w),len(w))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--radius',type=int,choices=range(1,10),default=7)
    p.add_argument('--threads',type=int,choices=range(1,7),default=3)
    p.add_argument('--even-next',action='store_true')
    a=p.parse_args()
    q=targets()
    require(q[1136]==TARGET,'queue index')
    colors=maps()
    print('checked 576 maps, eight classes of 72')
    with TemporaryDirectory() as td:
        tmp=Path(td)
        edges,cs=model(tmp)
        f=tmp/'model'
        seeds=f.read_bytes()[-240:]
        with f.open('ab') as out:
            out.write(b''.join(colors))
            for i in range(4):
                x=seeds[60*i:60*i+60]
                out.write(key(step(colors[i],step(x,D))))
        exe=tmp/'six'
        subprocess.run(['c++','-std=c++17','-O3','-march=native','-pthread',
                        Path(__file__).with_suffix('.cpp'),'-o',exe],check=True)
        subprocess.run([exe,str(a.threads),str(a.radius),str(int(a.even_next))],cwd=tmp,check=True)
        if (tmp/'routes').exists():answer(tmp,q,colors,edges,cs)
