"""Target-first exact four-run membership for a fixed edge/center body."""
from collections import Counter,defaultdict
from hashlib import sha256
from time import monotonic
import gzip,json
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_unseamed_three_run import act
from global_checker_route import A,B,End
from extend23 import check,rename
from model import identity,solved,step,play,undo,rotations

ED=tuple(range(24,36))

def solve(target,left,right,side,rotations_inv,budget=21):
    """All L·R·L·R runs; infer trits from edges, cores from centers.
    Returns minimum cost and a factorization per visible corner.
    """
    rs,ls=S[side],S[1-side]
    unit=bytes(range(12))
    assert all(proj(p,rs)==unit for p in left.trit+right.core)
    assert all(proj(p,ls)==unit for p in left.core+right.trit)
    assert all(p[:24]==identity[:24] for p in left.trit+right.trit)
    lc=[proj(p,rs) for p in left.core]
    lci=[inv(p) for p in lc]
    rt=[proj(p,rs) for p in right.trit]
    rti=[inv(p) for p in rt]
    lt=[proj(p,ls) for p in left.trit]
    lti=[inv(p) for p in lt]
    rc=[proj(p,ls) for p in right.core]
    rci=[inv(p) for p in rc]
    a0=bytes(solved[i] for i in rs)
    b0=bytes(solved[i] for i in ls)
    source={act(a0,p):c for c,p in enumerate(lc)}
    assert len(source)==11520
    le=[proj(p,ED) for p in left.trit]
    re=[proj(p,ED) for p in right.trit]
    lm=[min(left.depth[81*c+i] for c in range(11520)) for i in range(81)]
    rm=[min(right.depth[81*c+i] for c in range(11520)) for i in range(81)]
    pair=defaultdict(list)
    for i,p in enumerate(le):
        for j,q in enumerate(re):pair[mul(p,q)].append((i,j))
    # Lazy indexes on the other side's color palette, with all collisions.
    back_cache={}
    corner_index={p[:24]:i for i,p in enumerate(left.core)}
    corner_values={v:i for i,v in enumerate(sorted(step(solved,p)[:24] for p in left.core))}
    assert len(corner_index)==len(corner_values)==11520
    assert set(corner_index)=={p[:24] for p in right.core}
    best={}
    counts=Counter()
    for rr,(rot,ri) in enumerate(rotations_inv):
        y=step(target,ri)
        e=bytes(v-24 for v in y[24:36])
        assert sorted(e)==list(range(12))
        ya=bytes(y[h] for h in rs)
        yb=bytes(y[h] for h in ls)
        for k,pk in enumerate(le):
          for l,pl in enumerate(re):
            need=mul(e,inv(mul(pk,pl)))
            for i,j in pair.get(need,()):
                counts['edge_tuples']+=1
                if lm[i]+rm[j]+lm[k]+rm[l]>budget:continue
                counts['lower_bound_pass']+=1
                # y_rs = solved_rs Lcore[c] Rtrit[j] Lcore[e] Rtrit[l].
                za=act(ya,rti[l])
                pairs_ce=[]
                for ec,p in enumerate(lci):
                    c=source.get(act(act(za,p),rti[j]))
                    if c is not None:pairs_ce.append((c,ec))
                if not pairs_ce:continue
                counts['rs_pairs']+=len(pairs_ce)
                if i not in back_cache:
                    back=defaultdict(list)
                    bi=act(b0,lt[i])
                    for d,p in enumerate(rc):back[act(bi,p)].append(d)
                    back_cache[i]=back
                pairs_df=[]
                for f,p in enumerate(rci):
                    z=act(act(yb,p),lti[k])
                    pairs_df.extend((d,f) for d in back_cache[i].get(z,()))
                counts['ls_pairs']+=len(pairs_df)
                for c,ec in pairs_ce:
                  for d,f in pairs_df:
                    cost=left.depth[81*c+i]+right.depth[81*d+j]+left.depth[81*ec+k]+right.depth[81*f+l]
                    if cost>budget:continue
                    cp=mul(mul(left.core[c][:24],right.core[d][:24]),
                           mul(left.core[ec][:24],right.core[f][:24]))
                    ix=corner_values.get(act(act(solved[:24],cp),rot[:24]))
                    assert ix is not None
                    counts['charged_products']+=1
                    if ix not in best or cost<best[ix][0]:
                        path=(c,i,d,j,ec,k,f,l,rr)
                        best[ix]=(cost,path)
    return best,counts

def main(budget=21):
    start=monotonic()
    a,b=End(A),End(B)
    setup=monotonic()-start
    source=ROOT/'results/global-checker-adaptive-body.json'
    data=json.loads(source.read_text())
    # A legal body with a concrete <=21 witness, from the frozen source.
    original=json.loads((ROOT/'results/global-checker-four-run-compressed.json').read_text())['physical_samples'][0]
    target=bytes.fromhex(original['state'])
    assert target[24:].hex()==data['target_body']
    check(target,[int(c,16) for c in original['solution']],21)
    ris=[(r,inv(r)) for r in rotations]
    scan=monotonic()
    allbest={}
    stats=[]
    for side,(left,right) in enumerate(((a,b),(b,a))):
        best,counts=solve(target,left,right,side,ris,budget)
        stats.append(dict(counts,covered=len(best)))
        for ix,(cost,path) in best.items():
            if ix not in allbest or cost<allbest[ix][0]:
                allbest[ix]=(cost,side,path)
    scan_seconds=monotonic()-scan
    controls=[]
    for side,(left,right) in enumerate(((a,b),(b,a))):
        def short_indices(end):
            return [n for n in range(933120) if 2<=end.depth[n]<=5]
        li,ri=short_indices(left),short_indices(right)
        indices=(li[137],ri[211],li[199],ri[97])
        c,i=divmod(indices[0],81);d,j=divmod(indices[1],81)
        e,k=divmod(indices[2],81);f,l=divmod(indices[3],81)
        path=left.path(indices[0])+right.path(indices[1])+left.path(indices[2])+right.path(indices[3])
        assert len(path)<=21
        planted=step(play(solved,path),rotations[3])
        got,_=solve(planted,left,right,side,ris)
        corners={v:i for i,v in enumerate(sorted(step(solved,p)[:24] for p in left.core))}
        ix=corners[planted[:24]]
        assert ix in got and got[ix][0]<=len(path)
        cost,(c,i,d,j,e,k,f,l,rr)=got[ix]
        recovered=left.path(81*c+i)+right.path(81*d+j)+left.path(81*e+k)+right.path(81*f+l)
        assert step(play(solved,recovered),rotations[rr])==planted
        check(planted,rename(rotations[rr],undo(recovered)),21)
        controls.append(dict(side=side,known=len(path),recovered=cost))
    corner_states=sorted(step(solved,p)[:24] for p in a.core)
    corner_ids={v:i for i,v in enumerate(corner_states)}
    # Independent full-state breadth-first search through depth four. Every
    # word of length <=4 belongs to one of the two four-run languages.
    shallow=step(play(solved,[a.moves[0],b.moves[0],a.moves[2],b.moves[2]]),rotations[3])
    frontier={solved}
    distances={solved:0}
    from model import moves
    for depth in range(1,5):
        nxt={step(x,m) for x in frontier for m in moves}
        frontier=nxt-distances.keys()
        distances.update((x,depth) for x in frontier)
    expected={}
    for state,depth in distances.items():
        for rot in rotations:
            y=step(state,rot)
            if y[24:]!=shallow[24:]:continue
            ix=corner_ids[y[:24]]
            expected[ix]=min(expected.get(ix,255),depth)
    actual={}
    for side,(left,right) in enumerate(((a,b),(b,a))):
        found,_=solve(shallow,left,right,side,ris,budget=4)
        for ix,(cost,_) in found.items():
            actual[ix]=min(actual.get(ix,255),cost)
    assert actual==expected and actual
    shallow_control=dict(full_state_bfs_states=len(distances),matched_corners=len(actual),depth=4)
    lines=[]
    replayed=0
    for ix in range(11520):
        if ix not in allbest:lines.append(f'{ix}\t-\n');continue
        cost,side,path=allbest[ix]
        c,i,d,j,e,k,f,l,rr=path
        left,right=((a,b),(b,a))[side]
        word=left.path(81*c+i)+right.path(81*d+j)+left.path(81*e+k)+right.path(81*f+l)
        state=corner_states[ix]+target[24:]
        assert len(word)==cost and step(play(solved,word),rotations[rr])==state
        sol=rename(rotations[rr],undo(word))
        check(state,sol,budget)
        replayed+=1
        lines.append(f'{ix}\t{cost}\t{side}\t'+','.join(map(str,path))+'\t'+''.join(format(m,'x') for m in sol)+'\n')
    raw=''.join(lines).encode()
    (ROOT/f'results/global-checker-adaptive-four-run-{budget}.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    return dict(input_sha256=sha256(source.read_bytes()).hexdigest(),
        target_body=target[24:].hex(),budget=budget,corner_population=11520,
        covered=len(allbest),holes=11520-len(allbest),orders=stats,
        cost_histogram=dict(sorted(Counter(v[0] for v in allbest.values()).items())),
        ledger_sha256=sha256(raw).hexdigest(),dual_replayed=replayed,planted_controls=controls,shallow_control=shallow_control,
        setup_seconds=round(setup,3),scan_seconds=round(scan_seconds,3),
        total_seconds=round(monotonic()-start,3),
        scope='Exact fixed-body membership for both four-run orders with arbitrary '
              'checkerboard runs, all frames, shortest run prices. No global exclusion.')
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--budget',type=int,choices=(21,23),default=21)
    args=parser.parse_args()
    print(json.dumps(main(args.budget),indent=2))
