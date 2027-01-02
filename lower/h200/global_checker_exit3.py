"""Costed seven-move openings against the frozen six-move body gaps."""
from global_checker_complete3 import *
from collections import Counter
def run7():
    from audit_rows import corners
    universe={c+body(False)[24:] for c in corners()}
    with gzip.open(folder/'remaining.txt.gz','rt') as f:
        gaps={mul(c,mul(bytes.fromhex(l.strip()),p)) for l in f for p,c in align(body(False)[24:])}
    require(len(gaps)==3121 and gaps<=universe,'frozen')
    old=gaps.copy()
    union={}
    with TemporaryDirectory() as tmp:
        exe=tmp+'/join'
        subprocess.run(['c++','-O3','-std=c++17','global_checker_complete3.cpp','-o',exe],check=True)
        for f in sys.argv[2:]:
            src=Path(f)
            start=perf_counter()
            hits=trial(exe,'inverse' in src.name,src)
            require(hits.keys()<=universe,'body')
            print(src.name,'seconds',perf_counter()-start,'hits',len(hits),'fresh vs frozen',len(old&hits.keys()),'increment',len(gaps&hits.keys()))
            for v in gaps&hits.keys():union[v]=hits[v]
            gaps-=hits.keys()
    print('fresh',len(union),'remaining',len(gaps),'lengths',Counter(map(len,union.values())))
    Path(sys.argv[1]).write_text(''.join(x.hex()+'\t'+''.join(format(i,'x') for i in union[x])+'\n' for x in sorted(union)))
if __name__=='__main__':run7()
