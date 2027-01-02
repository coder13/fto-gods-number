"""All-frame/order audit of the frozen target-first mixed-route example.

Only prefixes through three, one empty or charged two-turn seam, and
one full checkerboard action on each side are admitted.
"""
from collections import Counter,defaultdict
from time import monotonic
import json
from global_checker_disjoint_sheets import prefixes
from global_checker_five_run_join import Transport,action
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from extend23 import check,rename
from model import solved,step,play,undo,rotations

def main():
    start=monotonic()
    ends=[End(A),End(B)]
    ts=[Transport(e,S[s]) for s,e in enumerate(ends)]
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    te=lambda x:bytes(v-24 for v in x[24:36])
    corner={step(solved,p)[:24]:p[:24] for p in ends[0].core}
    seams=[((),(3,0)),((),(0,3))]
    tables={}
    for side in (0,1):
      left,right=ends[side],ends[1-side]
      bc=[p[:24] for p in right.core]
      bi={p:i for i,p in enumerate(bc)}
      ae=[te(p) for p in left.trit];be=[te(p) for p in right.trit]
      for sn,word in enumerate(seams[side]):
        u=play(bytes(range(60)),word)
        table=defaultdict(list)
        for i,p in enumerate(ae):
          for j,q in enumerate(be):
            table[mul(mul(p,te(u)),q)].append((i,j))
        post=[mul(proj(u,S[side]),proj(q,S[side])) for q in right.trit]
        tables[side,sn]=(u,table,post,bi)
    inventory=prefixes(3)
    setup=monotonic()-start
    target=bytes.fromhex(json.loads(
        (ROOT/'results/global-checker-coset-transfer.json').read_text()
    )['restricted_over_budget_example']['state'])
    def search(target):
        results=[];best=None
        for frame,rot in enumerate(rotations):
          y=step(target,inv(rot))
          for side in (0,1):
            left,right=ends[side],ends[1-side]
            counts=Counter()
            if y[:24] not in corner or sorted(y[h] for h in S[side])!=sorted(colors[side]*3):
                # Each of the four colors occurs three times.
                results.append(dict(frame=frame,side=side,compatible=False));continue
            Y=corner[y[:24]]
            candidates=[]
            for x,w in inventory:
              oid,tx=ts[side].which[enc(x,side)]
              X=corner[x[:24]]
              rel=mul(inv(te(x)),te(y))
              for sn,seam in enumerate(seams[side]):
                u,table,post,bi=tables[side,sn]
                for i,j in table.get(rel,()):
                  counts['edge_pairs']+=1
                  wanted=action(enc(y,side),inv(post[j]))
                  oy,ty=ts[side].which[wanted]
                  if oy!=oid:continue
                  for h in ts[side].stab[oid]:
                    c=ts[side].index[mul(mul(inv(tx),h),ty)]
                    d=bi[mul(inv(mul(mul(X,left.core[c][:24]),u[:24])),Y)]
                    cost=len(w)+left.depth[81*c+i]+len(seam)+right.depth[81*d+j]
                    word=list(w)+left.path(81*c+i)+list(seam)+right.path(81*d+j)
                    if play(solved,word)!=y:continue
                    counts['full_matches']+=1
                    candidates.append((cost,word))
            minimum=min((c for c,w in candidates),default=None)
            if minimum is not None:
                cost,word=min(candidates,key=lambda v:v[0])
                solution=rename(rot,undo(word))
                assert len(solution)==cost
                check(target,solution,cost)
                if best is None or cost<best['cost']:
                    best=dict(cost=cost,frame=frame,side=side,
                              solution=''.join(format(m,'x') for m in solution))
            results.append(dict(frame=frame,side=side,compatible=True,
                                counts=counts,minimum=minimum))
        return results,best
    results,best=search(target)
    # A nontrivial transported positive exercises the other order and seam.
    planted_word=[0,3]+ends[1].path(81*9+53)+[0,3]+ends[0].path(81*71+80)
    planted=step(play(solved,planted_word),rotations[5])
    _,control=search(planted)
    assert control is not None and control['cost']<=len(planted_word)
    assert results[0]['minimum']==24
    return dict(target=target.hex(),prefix_depth=3,results=results,best=best,
        planted_control=dict(known_cost=len(planted_word),found_cost=control['cost'],
                             frame=control['frame'],side=control['side']),
        setup_seconds=round(setup,3),total_seconds=round(monotonic()-start,3),
        scope='All 12 goal frames and both orders, prefixes through three, '
              'empty seam or the fixed opposite-side two-turn seam. '
              'This is a restricted-route decision for one target.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
