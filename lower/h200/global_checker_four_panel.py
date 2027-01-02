"""Costed four-interruption forward and reciprocal additions to the eight-body panel."""
from global_checker_complete3 import *
from global_checker_panel_gaps import keys,corners
from collections import Counter
import json
def mappings():
    trans={}
    for name in ('inverse-projected.tsv','seven/inverse.tsv','four/inverse.tsv'):
        for _,j,_,raw in map(str.split,(folder/name).read_text().splitlines()):
            j=int(j)
            z=play(solved,undo([int(c,16) for c in raw]))
            if j not in trans:
                (p,c),=[(p,c) for p,c in align(z[24:36]+frames[j][36:]) if p[36] not in sites]
                trans[j]=p,c
            p,c=trans[j]
            x=mul(c,mul(z,p))
            require(all(x[i]==body(False)[i] for i in list(range(24,36))+list(sites)),'edge and inactive')
            require(play(x,rename(p,[int(a,16) for a in raw])) in frames,'transport')
    require(len(trans)==12,'frames')
    return trans

def run():
    begin=perf_counter()
    outdir=Path(sys.argv[1])
    outdir.mkdir(exist_ok=True)
    trans=mappings()
    table=[dict(frame=j,p=p.hex(),c=c.hex(),turns=rename(p,list(range(16)))) for j,(p,c) in sorted(trans.items())]
    (outdir/'mapping.json').write_text(json.dumps(table,indent=2)+'\n')
    starts={j:[mul(inv(c),mul(solved[:24]+key,inv(p))) for key in keys] for j,(p,c) in trans.items()}
    with gzip.open(folder/'reciprocal-left.txt.gz','rt') as f:
        gaps={bytes.fromhex(l) for l in f}
    require(len(gaps)==9180 and all(x[24:] in keys and x[:24] in corners for x in gaps),'domain')
    out={}
    with TemporaryDirectory() as tmp:
        exe=tmp+'/four'
        subprocess.run(['c++','-O3','-std=c++17','global_checker_complete3.cpp','-o',exe],check=True)
        print('setup',perf_counter()-begin)
        for rev in (False,True):
            t=perf_counter()
            source=folder/'four'/('inverse.tsv' if rev else 'all.tsv')
            panel=[body(True)]*9 if rev else [body(False)]+[solved[:24]+k for k in keys]
            result,jobs=trial(exe,rev,source,panel,starts if rev else None)
            print(result.stderr)
            rows=[{} for _ in panel]
            for line in result.stdout.splitlines():
                i,k,h=line.split()
                i=int(i)
                j,pre=jobs[int(k)]
                w=pre+[int(a,16) for a in h]
                if rev:
                    p,c=trans[j]
                    x=mul(c,mul(play(solved,undo(w)),p))
                    v=rename(p,w)
                else:
                    x=play(frames[j],w)
                    v=undo(w)
                require(x[24:]==(keys[i-1] if i else body(False)[24:]) and len(w)<=23,'physical')
                if x not in rows[i] or len(v)<len(rows[i][x]):rows[i][x]=v
            require(len(rows[0])==(2252 if rev else 3134),'control')
            for i,r in enumerate(rows):
                for x,w in r.items():check(x,w)
                fresh=r.keys()&gaps
                print(i,len(r),len(fresh),len(fresh-out.keys()))
                for x in sorted(fresh):out.setdefault(x,r[x])
            print('union added',len(out),'elapsed',perf_counter()-t)
    left=gaps-out.keys()
    print('remaining',[sum(x[24:]==k for x in left) for k in keys],Counter(Counter(x[:24] for x in left).values()))
    (outdir/'added.tsv').write_text(''.join(x.hex()+'\t'+''.join(format(m,'x') for m in out[x])+'\n' for x in sorted(out)))
    (outdir/'left.txt').write_text(''.join(x.hex()+'\n' for x in sorted(left)))
if __name__=='__main__':run()
