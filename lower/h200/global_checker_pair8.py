"""Necessary complete-row test for two arbitrary B balls of radius <=8."""
from global_checker_all_stripes import *

def main():
    tips=(0x130a07110e03170801150c05).to_bytes(12,'little')
    def code(p):return sum(tips.index(p[j])<<(4*i) for i,j in enumerate(tips))
    full=(1<<81)-1
    data={x%(1<<48):(x>>(160+81*8))&full for x in shell()}
    mask={p[:24]:data[code(p)] for p in bank(A)}
    require(len(mask)==11520,'all corners')
    empty=[c for c,v in mask.items() if not v]
    complete=[c for c,v in mask.items() if v==full]
    require(len(empty)==1 and len(complete)==24,'rows')
    e=empty[0]
    shifts=[mul(c,inv(e)) for c in complete]
    tr=[edge(play(identity,trits(i))) for i in range(81)]
    rank={t:i for i,t in enumerate(tr)}
    orders=[[rank[mul(t,u)] for u in tr] for t in tr]
    require(all(sorted(p)==list(range(81)) for p in orders),'trit permutations')
    count=Counter()
    gaps=[]
    for r in shifts:
        # Each row has at least this many misses for every trit shift.
        low=sum(max(0,81-v.bit_count()-mask[mul(r,c)].bit_count()) for c,v in mask.items())
        gaps.append(low)
        if low:continue
        live=range(81)
        for i,c in enumerate(sorted(mask,key=lambda c:mask[c].bit_count())):
            other=mask[mul(r,c)]
            if other==full or mask[c]==full:continue
            holes=[j for j in range(81) if not mask[c]>>j&1]
            live=[k for k in live if all(other>>orders[k][j]&1 for j in holes)]
            if not live:break
        count[len(live)]+=1
    print('empty',code(e),'complete',len(complete),'row lower bounds',Counter(gaps),'survivors by shift',count)
if __name__=='__main__':main()
