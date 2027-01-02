"""Drop only the corners at a splice point, retaining exact physical bodies."""
import gzip,sys,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from collections import Counter,defaultdict
from model import moves,frames,allow,step,play,require,undo
from extend23 import check
d=Path('results/global-reverse3')
def load():
    with gzip.open(d/'four/panel-left.txt.gz','rt') as f:
        gaps={bytes.fromhex(l) for l in f}
    keys={x[24:] for x in gaps}
    rows={}
    for name in ('solutions','extra','panel','seven/panel','reciprocal6','reciprocal7','four/panel-added'):
        with gzip.open(d/(name+'.tsv.gz'),'rt') as f:
            for l in f:
                s,w=l.split()
                x=bytes.fromhex(s)
                if x[24:] in keys and (x not in rows or (len(w),w)<(len(rows[x]),rows[x])):
                    rows[x]=w
    require(len(rows)==85638 and len(gaps)==6522 and not rows.keys()&gaps,'snapshot')
    return gaps,rows
def short(rows,width):
    with TemporaryDirectory() as tmp:
        p=Path(tmp)
        subprocess.run(['c++','-std=c++17','-O3','family_wave_body_splice.cpp','-o',p/'splice'],check=True)
        (p/'in').write_text('\n'.join([*(m.hex() for m in moves),*(f.hex() for f in frames),allow.hex(),str(len(rows)),*(x.hex()+' '+w for x,w in rows.items())])+'\n')
        subprocess.run([p/'splice',p/'in',str(width),str(len(rows)),p/'out'],check=True)
        for l in (p/'out').read_text().splitlines():
            x,w,*meta=l.split()
            yield bytes.fromhex(x),w,meta
if __name__=='__main__':
    t=perf_counter()
    gaps,rows=load()
    print('load',perf_counter()-t,flush=True)
    out={}
    for x,w,meta in short(rows,int(sys.argv[2])):
        require(x in gaps,'fresh')
        check(x,[int(c,16) for c in w])
        out[x]=w
    print(len(out),Counter(x[24:] for x in out).values(),perf_counter()-t)
    Path(sys.argv[1]).write_text(''.join(x.hex()+'\t'+out[x]+'\n' for x in sorted(out)))
