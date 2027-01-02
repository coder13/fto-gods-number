from collections import Counter
from pathlib import Path
import gzip
import subprocess
from tempfile import TemporaryDirectory
from inverse_six_test import conjugate
from model import identity,stabilizer,allow,group_actions,solved,moves,undo
from order_six import targets,audit,pilot
from run import parse,fmt


def main():
    q=targets()
    old=pilot(q)
    p,c=next((p,c) for p,c in stabilizer('-')[0] if conjugate(p)[:8]==(5,0,2,3,6,1,7,4))
    data=[identity,*moves,allow,p,c,solved,*(v for g in group_actions() for v in g),*q]
    with TemporaryDirectory(dir=Path(__file__).parent,prefix='six_triples_') as td:
        exe=Path(td)/'search'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_suffix('.cpp')),'-o',exe],check=True)
        text=subprocess.check_output([exe],input='\n'.join(' '.join(map(str,row)) for row in data)+'\n',text=True)
    lines=[]
    for row in text.splitlines():
        i,g,s=row.split()
        i=int(i)
        a=group_actions()[int(g)][0]
        m=conjugate(bytes(a.index(j) for j in identity))
        w=undo([m[j] for j in parse(s)])
        lines.append(f'{i}\t{q[i].hex()}\t{fmt(w)}')

    found=audit(q,lines)
    root=Path(__file__).parent
    for name in ('six_pairs','six_alternate','six_fixed'):
        with gzip.open(root/(name+'.tsv.gz'),'rt') as f:
            old.update(audit(q,f))
    new={i:w for i,w in found.items() if i not in old}
    print('found',len(found),'net',len(new),Counter(map(len,new.values())))
    from six_pair_search import save
    save(q,new,root/'six_triples.tsv.gz')


if __name__=='__main__':main()
