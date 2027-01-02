"""Check inversion-fixed short blocks with paired prefixes and suffixes."""
from pathlib import Path
from collections import Counter
import gzip
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic
from model import identity,step,moves,play,group_actions,solved,undo,require
from inverse_six_test import conjugate
from six_pair_search import paired,close,save
from six_fixed_probe import discover,novel
from order_six import targets,audit,pilot
from run import fmt


def scan(queue,old,macros):
    p,c,pairs=paired()
    idx=[i for i,x in enumerate(queue) if i not in old and step(c,step(x,p))==x]
    actions=group_actions()
    rows=[solved,*[step(moves[i],moves[j]) for i,j in pairs],
          *(r for g in actions for r in g),*(queue[i] for i in idx)]
    for w,b in macros:
        a=play(identity,w)
        require(not b or step(p,a)==step(a,p),'not universal')
        rows.append([(23-len(w))//2,b,*a])
    data=f'{len(idx)} {len(macros)}\n'+'\n'.join(' '.join(map(str,r)) for r in rows)+'\n'
    with TemporaryDirectory() as tmp:
        binary=Path(tmp)/'scan'
        subprocess.run(['c++','-O3','-std=c++17',Path(__file__).with_suffix('.cpp'),'-o',binary],check=True)
        start=monotonic()
        out=subprocess.check_output([binary],input=data,text=True)
        print('search seconds',round(monotonic()-start,3))
    lines=[]
    for line in out.splitlines():
        k,g,u,path=line.split()
        i=idx[int(k)]
        a,_=actions[int(g)]
        inv=bytes(a.index(j) for j in identity)
        rename=conjugate(inv)
        blocks=[macros[int(u)][0] if ch=='X' else pairs[int(ch)] for ch in path]
        w=undo([rename[m] for block in blocks for m in block])
        lines.append(f'{i}\t{queue[i].hex()}\t{fmt(w)}')
    return audit(queue,lines)


if __name__=='__main__':
    q=targets()
    old=pilot(q)
    with gzip.open(Path(__file__).with_name('six_pairs.tsv.gz'),'rt') as f:
        old.update(audit(q,f))
    macros=novel(discover(6))
    print('macros',len(macros),Counter((len(w),b) for w,b in macros),flush=True)
    got=scan(q,old,macros)
    new=close(q,old,got)
    require(not set(new)&set(old),'duplicate')
    print('paired macros',len(got),'new after transfer',len(new),Counter(map(len,new.values())))
    save(q,new,Path(__file__).with_name('six_fixed.tsv.gz'))
