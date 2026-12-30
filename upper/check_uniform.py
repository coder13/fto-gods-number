"""Compare the Rust, CPU-transposed and CUDA sieves for the same ordered plans."""
from hashlib import sha256
from pathlib import Path
from ast import literal_eval
from collections import Counter
import re


def check(depth):
    prefix=f'sieve{depth}'
    rows=Path(prefix+'-original.log').read_text().splitlines()
    assert len(rows)==400
    m=re.fullmatch(r'short union (\d+) inverse corners 11520 setup omitted',rows[0])
    assert m
    initial=int(m[1])*960
    src=Path(prefix+'-cpu.log').read_bytes()
    assert src==Path(prefix+'-audit.log').read_bytes()
    gpu=Path(prefix+'-fast.log').read_text().splitlines()
    base=src.decode().splitlines()
    assert len(gpu)==len(base)==133
    samples=Path('uniform15.log').read_text().splitlines()[2:135]
    tested=set()
    first=Counter()
    unresolved=0
    compared=0
    for i,line in enumerate(base):
        slot,n,left,*hist=map(int,line.split())
        assert slot not in tested and n and 1+len(hist)==n<=20
        tested.add(slot)
        assert gpu[i]==f'{slot} {n} {left}'
        expected=samples[i].split()
        assert len(expected)==5 and int(expected[1])==slot
        distinct,sieve,refined=rows[3*i+1:3*i+4]
        assert distinct==f'slot {slot} distinct short D {expected[2]}'
        assert min(int(expected[2]),20)==n
        target=f'slot {slot} sieve omitted remaining {left} histogram from route two '
        assert sieve.startswith(target) and literal_eval(sieve[len(target):])==hist
        assert initial>=max([left,*hist]) and hist==sorted(hist,reverse=True)
        assert left==([initial]+hist)[-1]
        assert refined.startswith(f'slot {slot} refine words ')
        assert f' oriented pairs {12*left} ' in refined
        assert ' unresolved pairs 0 unresolved triples 0 per orientation ' in refined
        assert literal_eval(refined.split('per orientation ')[1])==[0]*12
        compared+=len(hist)
        if left:
            print(depth,'slot',slot,'fixed survivors',left,'after refinement',0)
        if i>=5:
            unresolved+=left
            first[hist.index(0)+2 if left==0 else 0]+=1
    print(depth,'plans',len(tested),'stage counts matched',compared,'initial per plan',initial)
    print('sample',sum(first.values()),'unresolved before refinement',first[0],
          'pairs',unresolved,'first zero (0 unresolved)',sorted(first.items()))
    for file in (f'uniform{depth}.plans',prefix+'-audit.log',prefix+'-fast.log',prefix+'-original.log'):
        print(sha256(Path(file).read_bytes()).hexdigest(),file)


if __name__=='__main__':
    check(15)
    check(16)
