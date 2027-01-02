"""Costed B-core right cosets surviving a final A interruption."""
from global_checker_all_stripes import *
from collections import defaultdict
def main(double=False):
    start=perf_counter()
    bg={p[:24]:p for p in bank(B)}
    tips=(0x130a07110e03170801150c05).to_bytes(12,'little')
    def code(p):return sum(tips.index(p[j])<<(4*i) for i,j in enumerate(tips))
    bridge=(ROOT/'lean/Fto/Lower/GlobalCheckerBBridge.lean').read_text()
    flip=int(re.search(r'0x[0-9a-f]{120}',bridge).group(),16).to_bytes(60,'little')
    data={v%(1<<48):v>>160 for v in shell()}
    rows={p:data[code(mul(mul(flip,p),flip))] for p in bg}
    full=(1<<81)-1
    def cover(h):
        for c in sorted(rows,key=lambda c:(rows[c]>>648&full).bit_count()):
            mask=0
            for r in h:
                mask|=rows[mul(r,c)]>>648&full
                if mask==full:break
            if mask!=full:return c,81-mask.bit_count()
        return None
    from model import undo
    from extend23 import check
    from functools import cache
    from pathlib import Path
    rank={edge(play(identity,trits(i))):i for i in range(81)}
    def price(p):
        j=rank[edge(mul(mul(flip,p),flip))]
        return next(d for d in range(12) if d==11 or rows[p[:24]]>>(81*d+j)&1)
    @cache
    def spell(p):
        if p==identity:return ()
        for m in (*B,*(x+8 for x in B)):
            q=mul(p,moves[m])
            if price(q)<price(p):return spell(q)+(m^8,)
        raise ValueError('descent')
    output=[]
    for a in ((0,) if double else (*A,*(i+8 for i in A))):
        mid=(0,3,9) if double else (a,)
        act=play(identity,mid)
        H={p[:24]:q[:24] for p in bg.values() if (q:=mul(mul(inv(act),p),act))==bg[q[:24]]}
        require(len(H)==36,'size')
        require(all(mul(x,y) in H for x in H for y in H),'group')
        print(a,'radius8 obstruction',cover(H.values()))
        if a!=0:continue
        if double:
            from global_checker_ordinary_double import compatible
            alt=[inv(h) for mid,ls in compatible() if mid!=(0,3,9) for h in ls]
        seen=set()
        counts=defaultdict(Counter)
        best={}
        mins=Counter()
        for c in rows:
            if c in seen:continue
            group=[mul(c,x) for x in H]
            seen.update(group)
            for d in range(5,10):
                keys=[(rows[g]>>(81*d))&full for g in group]
                for i in range(81):counts[d][sum(v>>i&1 for v in keys)]+=1
            for i in range(81):
                costs=[next(d for d in range(12) if d==11 or rows[g]>>(81*d+i)&1) for g in group]
                m=min(costs)
                mins[m]+=1
                if m not in best or costs.count(m)>best[m][0]:
                    if double and m>=7:
                        t=mul(mul(flip,play(identity,trits(i))),flip)
                        base=mul(mul(t,inv(bg[t[:24]])),bg[c])
                        if any(price(mul(base,h))<m for h in alt):continue
                    best[m]=costs.count(m),c,i,costs
        print('minima',mins)
        for m,(n,c,i,costs) in sorted(best.items()):
            if m<7:continue
            # Relative moves h^-1 acting on the anchor's continuation.
            offsets=[inv(g) for g,d in zip(H.values(),costs) if d==m]
            require(cover(offsets) is None,'cover')
            t=mul(mul(flip,play(identity,trits(i))),flip)
            # t can move corners. Replace its corner component with identity.
            base=mul(mul(t,inv(bg[t[:24]])),bg[c])
            require(base[:24]==c and price(base)==costs[0],'base')
            for h,d in zip(H,costs):
                if d!=m:continue
                p=mul(base,bg[h])
                w=spell(p)+mid
                q=play(identity,w)
                shift=mul(mul(inv(act),bg[h]),act)
                require(q==mul(mul(base,act),shift) and len(w)==m+len(mid),'labelled')
                require(check(mul(solved,q),undo(list(w)))==solved,'replay')
                output.append(str(15-len(w))+' '+''.join(format(x,'x') for x in w)+' '+inv(shift).hex())
            if double:
                print(m,n,code(c),i,"full")
                continue
            # The opposite B turn commutes, giving the other two trit lifts.
            opp,=[moves[f] for f in B if mul(moves[f],moves[a])==mul(moves[a],moves[f])]
            shifts=[]
            for turn in (identity,opp,inv(opp)):
                delta=mul(mul(flip,inv(turn)),flip)
                coeff={}
                for j in range(81):
                    k=rank[edge(mul(delta,play(identity,trits(j))))]
                    coeff[j-k]=coeff.get(j-k,0)|(1<<k)
                for h,r in H.items():
                    first=mul(mul(base,bg[h]),turn)
                    after=mul(bg[r],turn)
                    require(mul(first,moves[a])==mul(mul(base,moves[a]),after),'full alignment')
                    shifts.append((price(first),inv(after[:24]),coeff))
            shifts.sort(key=lambda s:s[0])
            for budget in (15,16):
                gaps=0
                for x in rows:
                    bits=0
                    for d,rel,coeff in shifts:
                        v=rows[mul(rel,x)]>>(81*(budget-1-d))&full
                        for delta,cut in coeff.items():
                            bits|=(v&cut)<<delta if delta>=0 else (v&cut)>>-delta
                        if bits==full:break
                    gaps+=81-bits.bit_count()
                print('min',m,'all 108 min',shifts[0][0],'budget',budget,'gaps',gaps)
            print(m,n,code(c),i,'full')
        for d,v in counts.items():
            require(sum(v.values())==25920,'cosets')
            print('budget',d,'peak',max(v),'at least 8,12,24,32',*[sum(n for k,n in v.items() if k>=cut) for cut in (8,12,24,32)])
    if len(sys.argv)>1:Path(sys.argv[1]).write_text('\n'.join(output)+'\n')
    print('elapsed',perf_counter()-start)
if __name__=='__main__':main('--double' in sys.argv[2:])
