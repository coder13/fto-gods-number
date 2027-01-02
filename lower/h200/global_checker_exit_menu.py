"""Verify the fixed physical menu assumptions against the saved native audit."""
from collections import Counter
from pathlib import Path
from model import group_actions, moves, step, frames, identity

def audit():
    assert __debug__
    lines=[s.split() for s in Path(__file__).with_name('global_checker_prefix_eight.txt').read_text().splitlines()]
    def row(*head):
        found,=[x[len(head):] for x in lines if x[:len(head)]==list(head)]
        return list(map(int,found))
    base,aa,ab,*_=row('edge','413724')
    loss=row('loss','413724')
    base-=sum(loss[:2])
    need=369600**2*11520-base
    prices={}
    for mask in [1,4]:
        prices[mask]=need+row('signed','margin','413724',str(mask))[0]
    for mask in [2,8]:
        prices[mask]=need-row('shortfall','without','two-exit','deductions',str(mask))[0]
    assert prices[1]+prices[4]+loss[2]+loss[4]==aa
    assert prices[2]+prices[8]==ab and not loss[3] and not loss[5]
    assert (base,need)==(1293536197228154,280143725971846)
    assert max(prices.values())==279403755162084
    assert max(prices[2],prices[8])==268386467000264
    actions=set()
    for p,c in group_actions():
        inv=bytes(p.index(i) for i in identity)
        turns=tuple(moves.index(step(inv,step(m,p))) for m in moves)
        assert {step(c,step(f,p)) for f in frames}==set(frames)
        assert {turns[i]%8 for i in (0,1,2,5)} in ({0,1,2,5},{3,4,6,7})
        actions.add(turns)
    assert len(actions)==48
    pairs={(i,j) for i,m in enumerate(moves) for j,n in enumerate(moves) if step(m,n)!=step(n,m)}
    assert len(pairs)==192
    types=Counter()
    for i,j in pairs:
        pulls=Counter((t.index(i),t.index(j)) for t in actions)
        assert len(pulls)==48 and set(pulls)<=pairs
        orbit=min(pulls)
        assert set(pulls)=={(t[orbit[0]],t[orbit[1]]) for t in actions}
        types[orbit]+=1
    assert types=={(0,i):48 for i in (1,3,9,11)}
    print('48 pullbacks per signed pair verified, four transitive orbits')
    print('base',base,'residual',need,'orbit ceilings',prices)
    print('49-entry switched maximum',(49*max(prices.values())-48*need)//(max(prices.values())-max(prices[2],prices[8])))
if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions required')
    audit()
