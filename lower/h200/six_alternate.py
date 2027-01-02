"""Search products of words commuting with an order-three rotation.

Run python3 -B six_alternate.py. An existing archive is checked in place.
A missing archive is created only after replay. Solutions
may overlap other archives. Merge by case ID only after dual replay.
"""
from collections import Counter
from pathlib import Path
import gzip
from hashlib import sha256
import subprocess
from tempfile import TemporaryDirectory
from inverse_six_test import conjugate
from model import identity,stabilizer,allow,group_actions,solved,moves,undo,require
from order_six import targets,audit,pilot
from run import parse,fmt


def archive(q,lines,path):
    raw=('\n'.join(lines)+'\n').encode()
    found=audit(q,lines)
    require(len(found)==254,'changed order-three search')
    if path.exists():
        data=path.read_bytes()
        saved=gzip.decompress(data)
        checked=audit(q,saved.decode().splitlines())
        require(found.keys()==checked.keys() and
                all(len(found[i])==len(checked[i]) for i in found),'changed solution set or lengths')
        # Different standard libraries may traverse equal-length words
        # in different orders. Always retain the already audited file.
        print('existing archive', 'identical TSV' if saved==raw else 'equivalent tied solutions')
    else:
        data=gzip.compress(raw,mtime=0)
        require(gzip.decompress(data)==raw,'archive round trip')
        with path.open('xb') as f:f.write(data)
        print('created archive')
    print(path.name,sha256(data).hexdigest())
    return found


def main():
    q=targets()
    old=pilot(q)
    p,c=next((p,c) for p,c in stabilizer('-')[0] if conjugate(p)[:8]==(5,0,2,3,6,1,7,4))
    data=[identity,*moves,allow,p,solved,*(v for g in group_actions() for v in g),*q]
    with TemporaryDirectory(dir=Path(__file__).parent,prefix='six_alternate_') as td:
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
    found=archive(q,lines,Path(__file__).with_suffix('.tsv.gz'))
    print('found',len(found),'new vs pilot',len(found.keys()-old.keys()),Counter(map(len,found.values())))



if __name__=='__main__':main()
