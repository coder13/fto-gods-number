"""Positive overlap controls by putting one first-side turn into the opening."""
from global_checker_two_run_index import Index,split,short,sides,sample,frames,play,edge,check,undo,target,require
from global_checker_two_run_sample import groups,compose,inv,moves
from global_checker_two_run_separate import zones,proj

def test():
    banks=list(map(short,sides))
    _,stem,f,a,b=next(sample(0,11))
    ix=Index()
    seen=set()
    overlap=0
    repeated=0
    proofs={}
    for m in sides[0][:3]:
        w=stem+(m,)
        i=groups[0].index(compose(inv(edge(moves[m])),groups[0][a]))
        r=dict(side=0,opening=''.join(format(t,'x') for t in w),frame=f,a=i,b=b)
        row=split(r,banks)
        x=play(frames[f],w)
        direct={}
        for p,u in banks[0][groups[0][i]]:
            z=bytes(x[j] for j in p)+bytes(196)
            for q,v in banks[1][groups[1][b]]:
                if len(u)+len(v)<=11:
                    y=q.translate(z)
                    direct[y]=(u,v)
        common=seen.intersection(direct)
        overlap+=len(common)
        for y in sorted(common)[:8]:
            u,v=direct[y]
            require(edge(y)==target and play(frames[f],w+u+v)==y,'full')
            check(y,undo(w+u+v))
            body=tuple(proj(y,z) for z in zones)
            prior=ix.lookup(body)[y[:24]]
            check(*prior)
            require(prior[1]!=undo(w+u+v),'distinct sequence')
        delta=ix.insert(row,w)
        require(delta==len(direct)-len(common),'increment')
        repeated+=len(proofs.keys()&common)
        proofs.update(dict.fromkeys(common))
        seen.update(direct)
        print('move',m,'gross',len(direct),'added',delta,'already present',len(common))
    require(ix.count==len(seen) and ix.stats['cross_loss']==overlap>0 and repeated>0,'triple')
    print('union',ix.count,'overlap',overlap,'triple',repeated)

def audit_ties():
    from global_checker_two_run_index import panel
    from global_checker_two_run_separate import residual
    banks=list(map(short,sides))
    total=0
    for i,(r,w) in enumerate(panel(128)):
        row=split(r,banks)
        idx,_,s,x=row
        tied=[{k for k,v in a.items() if len(v)>1} for a in idx]
        if not all(tied):continue
        keys=list(residual(row,tied))
        loss=len(keys)-len(set(keys))
        if loss==0:continue
        seen={}
        duplicates=0
        for p,u in banks[s][groups[s][r['a']]]:
            z=bytes(x[j] for j in p)+bytes(196)
            for q,v in banks[1-s][groups[1-s][r['b']]]:
                if len(u)+len(v)>11:continue
                y=q.translate(z)
                if y in seen:
                    duplicates+=1
                    if duplicates<=4:
                        for t in (seen[y],u+v):
                            require(play(frames[r['frame']],w+t)==y and edge(y)==target,'physical')
                            check(y,undo(w+t))
                seen[y]=u+v
        require(duplicates==loss,'ties')
        print(i,r,loss)
        total+=loss
    require(total==1240,'total ties')
if __name__=='__main__':test();audit_ties()
