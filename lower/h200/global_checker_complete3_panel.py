"""Shared three-interruption scan for original plus eight active-palette neighbours."""
from global_checker_complete3 import *
from itertools import combinations
from collections import Counter
def run_panel():
    begin=perf_counter()
    x=body(False)
    panel=[x]
    for tri in combinations([36+3*j for j in A],3):
        for k in (1,2):
            y=bytearray(x)
            for j,i in enumerate(tri):y[i]=x[tri[(j+k)%3]]
            panel.append(bytes(y))
    prior=set()
    seven='--seven' in sys.argv
    source=folder/'seven/all.tsv' if seven else None
    total=len((source or folder/'projected.tsv').read_text().splitlines())
    for name in (('solutions','extra','panel') if seven else ('solutions','extra')):
        with gzip.open(folder/(name+'.tsv.gz'),'rt') as f:
            prior.update(bytes.fromhex(l.split()[0]) for l in f)
    with TemporaryDirectory() as tmp:
        exe=tmp+'/panel'
        subprocess.run(['c++','-O3','-std=c++17','global_checker_complete3.cpp','-o',exe],check=True)
        ready=perf_counter()
        result,jobs=trial(exe,False,source=source,panel=panel)
        end=perf_counter()
    print('cold prep',ready-begin,'process',end-ready,'native',result.stderr.strip())
    setup,scan,products,probes,hits,*_=result.stderr.split()
    require((int(products),int(probes))==((7832809725,52469626) if seven else (3404747355,14509269)) and len(result.stdout.splitlines())==int(hits),'totals')
    rows=[{} for _ in panel]
    sources=[set() for _ in panel]
    for line in result.stdout.splitlines():
        i,k,h=line.split()
        i=int(i);j,p=jobs[int(k)]
        w=p+[int(m,16) for m in h]
        y=play(frames[j],w)
        require(y[24:]==panel[i][24:] and len(w)<=23,'full')
        sources[i].add(int(k)//27)
        if y not in rows[i] or len(w)<len(rows[i][y]):rows[i][y]=undo(w)
    require(len(rows[0])==(7991 if seven else 4635),'control')
    out={}
    for i,v in enumerate(rows):
        for y,w in v.items():check(y,w)
        if not i:continue
        old={s for s in prior if s[24:]==panel[i][24:]}
        print(i,'direct',len(v),'old',len(old),'overlap',len(v.keys()&old),'fresh',len(v.keys()-old),'zero source rows',total-len(sources[i]))
        if not seven:require(old<=v.keys(),'panel baseline')
        out.update({y:w for y,w in v.items() if y not in old})
    Path(sys.argv[1]).write_text(''.join(y.hex()+'\t'+''.join(format(i,'x') for i in out[y])+'\n' for y in sorted(out)))
    print('fresh',len(out),'elapsed',perf_counter()-begin)
if __name__=='__main__':run_panel()
