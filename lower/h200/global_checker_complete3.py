"""Reconstruct every active-colour match of the seam-trimmed projection routes."""
from global_checker_all_stripes import *
from global_checker_rectangle_membership import btrits
from model import frames,undo
from extend23 import check,rename,group_actions
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,gzip

folder=Path('results/global-reverse3')
def body(inverse):
    e=bytes((6,3,1,4,2,7,5,0,10,8,9,11))
    return solved[:24]+bytes(j+24 for j in (inv(e) if inverse else e))+solved[36:]
def trial(exe,inverse,source=None,panel=None,reverse_starts=None,estimate=False):
    target=body(inverse)
    active=bytes(i for i in range(36,60) if i not in sites)
    def colour(y):return bytes(A.index(y[i]-36) for i in active)
    turns=[x for b in B for x in (b,b+8)]
    tr=[edge(play(identity,btrits(k))) for k in range(81)]
    rank={v:k for k,v in enumerate(tr)}
    # Indexed products in the 81-element projected edge group.
    compose=[[rank[mul(a,b)] for b in tr] for a in tr]
    inverse_rank=[rank[inv(a)] for a in tr]
    data=[turns,*[bytes(active.index(m[i]) for i in active) for m in moves],
          *[[tr.index(mul(p,edge(moves[i]))) for i in turns] for p in tr],colour(target)]
    if panel:data.extend(colour(y) for y in panel[1:])
    jobs=[]
    name='inverse-projected.tsv' if inverse else 'projected.tsv'
    for line in (source or folder/name).read_text().splitlines():
        _,j,n,raw=line.split()
        w=[int(c,16) for c in raw]
        p=w[:int(n)]
        x=play(frames[int(j)],p)
        extra=[] if reverse_starts is None else [v for z in reverse_starts[int(j)] for v in colour(play(z,p))]
        acts=[];runs=[[]];axes=[]
        for m in w[len(p):]:
            if m%8 in A:
                acts.append(m);runs.append([])
                g,=[b for b in B if mul(moves[m],moves[b])==mul(moves[b],moves[m])]
                axes.append(B.index(g))
            else:runs[-1].append(m)
        base=[rank[edge(play(identity,h))] for h in runs]
        head=[23-len(acts)-len(p),len(acts),*colour(x),*extra,*acts,*axes]
        for shifts in product(range(3),repeat=len(acts)):
            offsets=base.copy()
            for i,k in enumerate(shifts):
                r=k*3**axes[i]
                offsets[i]=compose[offsets[i]][r]
                offsets[i+1]=compose[inverse_rank[r]][offsets[i+1]]
            data.append([len(jobs),*head,*offsets])
            jobs.append((int(j),p))
    raw='\n'.join(' '.join(map(str,row)) for row in data)
    if panel:
        result=subprocess.run([exe,'--panel' if reverse_starts is None else '--reverse-panel'],input=raw,text=True,capture_output=True,check=True)
        return result,jobs
    result=subprocess.run([exe]+(['--control'] if '--control' in sys.argv else []),input=raw,text=True,capture_output=True,check=True)
    cap,probes,hits,brute,controls=map(int,result.stderr.split())
    if estimate:return cap,probes,brute,controls
    print('direct enumeration control',brute,controls)
    if '--control' in sys.argv:require(brute>=5000000 and controls>0,'controls')
    if source is None:require(cap==(1211150913 if inverse else 3404747355),'exact polynomial agreement')
    require(hits==len(result.stdout.splitlines()),'all records')
    best={}
    for line in result.stdout.splitlines():
        k,h=line.split()
        j,p=jobs[int(k)]
        w=p+[int(i,16) for i in h]
        y=play(frames[j],w)
        require(y[24:]==target[24:] and len(w)<=23,'exact')
        if y not in best or len(w)<len(best[y]):best[y]=w
    print('inverse',inverse,'products probes raw',cap,probes,hits,'direct',len(best))
    out={}
    for y,w in best.items():
        z=play(solved,undo(w)) if inverse else y
        r=w if inverse else undo(w)
        for p,c in align(z[24:]):
            x=mul(c,mul(z,p))
            v=rename(p,r)
            check(x,v)
            if x not in out or len(v)<len(out[x]):out[x]=v
    return out
from functools import cache
@cache
def align(s):
    y=solved[:24]+s
    return [(p,c) for p,c in group_actions() if mul(c,mul(y,p))[24:]==body(False)[24:]]
def run():
    start=perf_counter()
    prior=set()
    for name in ('solutions','extra','inverse-extra'):
        with gzip.open(folder/(name+'.tsv.gz'),'rt') as f:
            prior.update(bytes.fromhex(l.split()[0]) for l in f)
    orig={x for x in prior if x[24:]==body(False)[24:]}
    with TemporaryDirectory() as tmp:
        exe=tmp+'/complete'
        subprocess.run(['c++','-O3','-std=c++17','global_checker_complete3.cpp','-o',exe],check=True)
        a=trial(exe,False)
        b=trial(exe,True)
    both=a|b
    print('paired',len(a),len(b),'overlap',len(a.keys()&b.keys()),'union',len(both),'missed prior',len(orig-both.keys()),'elapsed',perf_counter()-start)
    require(orig<=both.keys(),'regression')
    from audit_rows import corners
    universe={c+body(False)[24:] for c in corners()}
    require(both.keys()<=universe,'legal corners')
    gaps=universe-both.keys()
    reps={min(mul(c,mul(x,p)) for p,c in align(x[24:])) for x in gaps}
    require(all(mul(c,mul(x,p)) in gaps for x in gaps for p,c in align(x[24:])),'hole symmetry')
    print('uncovered states and classes',len(gaps),len(reps))
    Path(sys.argv[1]+'.gaps').write_text(''.join(x.hex()+'\n' for x in sorted(reps)))
    Path(sys.argv[1]).write_text(''.join(x.hex()+'\t'+''.join(format(i,'x') for i in both[x])+'\n' for x in sorted(both.keys()-prior)))
if __name__=='__main__':run()
