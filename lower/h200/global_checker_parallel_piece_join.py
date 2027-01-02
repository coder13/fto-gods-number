"""Join complementary piece loops by their intermediate centre colours.

Unlike independent centre guards, this allows the edge loop to disturb
centres if the corner loop restores them. The inverse corner projection
is the join key. All costs include both directions of the shared opening.
"""
from collections import Counter, defaultdict
import argparse, json, time
from pathlib import Path
from global_checker_parallel_piece_loops import (
    read_bank, conjugators, mul, inv, visible, identity, solved, play, undo)
from extend23 import check

def main(count_only=False):
    start=time.monotonic()
    eb,cb,hashes=read_bank()
    best={}; totals=Counter(); samples=[]; rows=[]; processed=0
    for g in conjugators(2):
        p=play(identity,g);pi=inv(p);base=visible(p)
        edge=defaultdict(dict);corner=defaultdict(dict)
        for bank,table,part in ((eb,edge,'e'),(cb,corner,'c')):
            for a,w in bank:
                if 2*len(g)+len(w)>23:continue
                # b.e.c has b's centres iff b.e and b.c^-1 agree there.
                guard=a if part=='e' else inv(a)
                z=bytes(base[guard[i]] for i in range(36,60))
                s=visible(mul(mul(p,a),pi))
                key=s[24:36] if part=='e' else s[:24]
                old=table[z].get(key)
                if old is None or len(w)<len(old[0]):table[z][key]=(w,a)
        count=0;independent=0
        for z in sorted(edge.keys() & corner.keys()):
          for e,(ew,ep) in edge[z].items():
            for c,(cw,cp) in corner[z].items():
              cost=2*len(g)+len(ew)+len(cw)
              if cost>23:continue
              count+=1
              if z==base[36:]:independent+=1
              if count_only:continue
              state=c+e+solved[36:]
              assert visible(mul(mul(mul(mul(p,ep),cp),pi),identity))==state
              key=(c,e)
              if cost<best.get(key,99):
                  best[key]=cost
                  if len(samples)<32 and (count==1 or count%997==0):
                      w=g+ew+cw+tuple(undo(g))
                      assert len(w)==cost and play(solved,w)==state
                      assert check(state,undo(w),23)==solved
                      samples.append(dict(state=state.hex(),scramble=''.join(format(m,'x') for m in w)))
        totals[len(g)]+=count
        rows.append((len(g),count,independent))
        processed+=1
        if not count_only and len(best)>3000000:
            raise ValueError('pilot unique-state budget exceeded; rerun --count-only')
    result=dict(scope='One shared conjugator of length <=2, one edge and one corner loop; '
                      'only their combined centre restoration is required.',
        input_sha256=hashes,conjugators=processed,products=sum(totals.values()),
        independently_guarded_products=sum(r[2] for r in rows),
        products_by_conjugator_length=dict(totals))
    if not count_only:
        result.update(distinct_pairs=len(best),duplicate_products=sum(totals.values())-len(best),
            cost_histogram=dict(sorted(Counter(best.values()).items())),
            fixed_center_fibre=11520*239500800,holes=11520*239500800-len(best),
            dual_replayed_samples=len(samples),samples=samples)
    result['seconds']=round(time.monotonic()-start,3)
    print(json.dumps(result,indent=2))
    return best
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--count-only',action='store_true')
    main(p.parse_args().count_only)
