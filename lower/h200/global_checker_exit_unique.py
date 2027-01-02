from model import solved, moves, frames, group_actions, step, identity
from collections import Counter
from pathlib import Path
import subprocess,sys,tempfile
if not __debug__: raise RuntimeError('assertions required')
actions=set()
for p,c in group_actions():
    inverse=bytes(p.index(i) for i in identity)
    actions.add(tuple(moves.index(step(inverse,step(m,p))) for m in moves))
assert len(actions)==48
pairs=Counter(min((t[i],t[j]) for t in actions)
              for i,a in enumerate(moves) for j,b in enumerate(moves)
              if step(a,b)!=step(b,a))
assert pairs=={(0,k):48 for k in [1,3,9,11]}
root=Path(sys.argv[1])
inc=root.parent/'jan1-cover'
colours={}
for f in frames:
    c=dict(zip(solved,f))
    assert bytes(c[x] for x in solved)==f
    colours[f.index(24)-24]=bytes(c.get(i,i) for i in range(60))
with tempfile.TemporaryDirectory() as td:
    exe=Path(td)/'count'
    subprocess.run(['c++','-O3','-std=c++17','-I',inc,Path(__file__).with_suffix('.cpp'),'-o',exe],check=True)
    data=(inc/'input2.txt').read_bytes()+b' MODEL '+b'\n'+b'\n'.join(' '.join(map(str,x)).encode() for x in [solved,*moves,*map(colours.get,range(12))])
    if '--terminal' in sys.argv or '--six' in sys.argv:
        from global_checker_terminal_probe import probe
        data+=b' '+probe(5,True)
    else:data+=b' 0'
    if '--six' in sys.argv:
        from global_checker_terminal_probe import components,B,inv
        core,trit=components(B)
        data+=b' 6 '+(b' '.join(str(i).encode() for p in [*map(inv,core),*trit] for i in p)+b' ')*2
    else:data+=b' 0'
    if '--seven' in sys.argv:
        byedge={}
        for p,c in group_actions():
            byedge[tuple(p.index(i)-24 for i in range(24,36))]=(p,c)
        assert len(byedge)==48
        src=list(map(int,(inc/'input2.txt').read_text().split()[:48*161]))
        data+=b' 1 '+b' '.join(str(x).encode() for g in range(48)
            for row in byedge[tuple(src[161*g:161*g+12])] for x in row)
    else:data+=b' 0'
    args=[exe,root/'edges.csv']
    if '--pairs' in sys.argv:
        assert '--six' in sys.argv
        stride=int(sys.argv[sys.argv.index('--stride8')+1]) if '--stride8' in sys.argv else 0
        assert stride>=0 and (not stride or '--seven' in sys.argv)
        args.append(str(stride))
    subprocess.run(args,input=data,check=True)
