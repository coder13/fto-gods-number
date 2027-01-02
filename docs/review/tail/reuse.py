"""Fit openings on one frozen body and test on the other. Includes all 208 canonical exits."""
from verify import *
from audit_rows import native_end
from statistics import median
from random import Random
def order(d,univ):
    todo=univ.copy()
    chosen=[];left=[]
    while todo:
        k=min(d,key=lambda k:(-len(d[k]&todo),k))
        if not d[k]&todo:break
        todo -= d[k];chosen.append(k);left.append(len(todo))
    return chosen,left
def hit(d,ks,univ):return len(univ&set().union(*(d[k] for k in ks)))
def analyze():
    es=End(A),End(B)
    ids={v:i for i,v in enumerate(sorted(step(solved,p)[:24] for p in es[0].core))}
    D={'6':{},'23':{}}
    U={s:set(range(11520))-set(stage(s)) for s in D}
    for j,(s,x,_,w,s0) in enumerate(jobs()):
        if len(w)!=2:continue
        rows=set()
        for line in open(f'{j}.tsv'):
            a,f,d,*t=map(int,line.split())
            seq=sum((es[(a+k)%2].path(81*c+i) for k,(i,c) in enumerate(zip(t[:6],t[6:]))),[])
            y=play(step(native_end(solved,seq),rotations[f]),w)
            assert y[24:]==x[24:]
            rows.add(ids[y[:24]])
        D[s][code(w)]=rows
    out=[]
    for s,t in (('6','23'),('23','6')):
        keys=sorted(D[s]);assert len(keys)==208
        train,left=order(D[s],U[s]);test,_=order(D[t],U[t]);rng=Random(5513)
        hist=Counter(sum(i in d for d in D[s].values()) for i in U[s])
        print(s,len(train),hist)
        rows=[]
        for k in (8,16,32,64,len(train)):
            if k>len(train):continue
            rand=sorted(hit(D[t],rng.sample(keys,k),U[t]) for _ in range(1000))
            r=dict(exits=k,train=hit(D[s],train[:k],U[s]),transferred=hit(D[t],train[:k],U[t]),test_fit=hit(D[t],test[:k],U[t]),random=[rand[49],median(rand),rand[949]])
            print(r);rows.append(r)
        out.append(dict(train=s,test=t,gaps_train=len(U[s]),gaps_test=len(U[t]),train_order=train,train_residual=left,hit_multiplicity=dict(sorted(hist.items())),scores=rows))
    Path('reuse.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':analyze()
