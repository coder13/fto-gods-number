from projected_pack import *
from collections import Counter
import sys
sys.path.insert(0,str(repo/'lower/h200'))
from global_checker_route import B, End
from model import identity,step,play,undo
def part(v):
    digits={}
    return tuple(digits.setdefault(x,len(digits)) for x in v)
if __name__=='__main__':
    end=End(B)
    group=Counter(part(frame[t[i]] for i in other) for t in end.core)
    print('unlabelled opposite colorings',len(group),'multiplicities',Counter(group.values()),flush=True)
    with tempfile.TemporaryDirectory() as f:
        exe=Path(f)/'counter'
        subprocess.run(['c++','-O3','-std=c++17',str(here/'projected_count.cpp'),'-o',str(exe)],check=True)
        palette=str(len(group))+'\n'+''.join(str(n)+' '+' '.join(map(str,z))+'\n' for z,n in group.items())
        with (here/'projected-count.tsv').open('w') as out:
            subprocess.run([str(exe)],input=palette+(here/'projected-pack.tsv').read_text(),stdout=out,text=True,check=True,timeout=90)
        print((here/'projected-count.tsv').read_text())
