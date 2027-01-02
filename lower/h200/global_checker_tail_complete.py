"""Full edge coset histogram and checks of the multiple-tail upper envelope."""
from collections import Counter
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from global_checker_tail_prices import N, COSETS, census, envelope, capacity, moves

def complete():
    src=Path(__file__).with_name('global_checker_tail_dense.cpp')
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'dense'
        run(['c++','-std=c++17','-O3',src,'-o',exe],check=True)
        data=' '.join(str(x-24) for p in moves for x in p[24:36])
        r=run([exe],input=data,capture_output=True,text=True,check=True)
    assert r.stdout==src.with_suffix('.tsv').read_text()
    h=[Counter() for _ in range(13)]
    for row in r.stdout.splitlines():
        d,n,f=map(int,row.split())
        assert n>0 and f>0 and n not in h[d]
        h[d][n]=f
    assert h[:8]==census()
    assert sum(sum(c.values()) for c in h)==COSETS
    print('layers',[sum(c.values()) for c in h])
    for k,m in [(6,2595),(7,277),(8,33),(9,6),(10,2),(11,1)]:
        a,b=capacity(h,k,m-1),capacity(h,k,m)
        assert a<N<=b
        print(k,m,a,b,a/N)
        if 8<=k<=10: print(list(envelope(h,m-1)))
    print('K8 m26',capacity(h,8,26)/N)
if __name__=='__main__': complete()
