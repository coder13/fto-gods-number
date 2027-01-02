"""Exact named-slice union for a paid arbitrary ≤1 entry followed by A and B.

Both endpoints use their native minimum labelled word prices. The key
(edge, normalized opposite palette, corner action) is injective on the
literal S0 slice. No symmetry images are counted.
"""
import argparse,gzip,hashlib,json,random
from collections import Counter,defaultdict
from pathlib import Path
from time import monotonic
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_route import A,B,End
from global_checker_interleaved_fiber import inv,mul,proj
from model import frames,moves,solved,play,undo
from family_wave_dual import check

def act(x,p):return p.translate(x+bytes(256-len(x)))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--depth',type=int,choices=(0,1),default=1)
    ap.add_argument('--slice',type=int,default=None)
    args=ap.parse_args()
    start=monotonic()
    a,b=End(A),End(B)
    s,t=S
    edge=tuple(range(24,36))
    ac=[proj(p,s) for p in a.core]
    acorner=[p[:24] for p in a.core]
    bc=[p[:24] for p in b.core]
    bindex={p:i for i,p in enumerate(bc)}
    assert set(acorner)==set(bc) and len(bindex)==11520
    assert all(proj(p,t)==bytes(range(12)) for p in a.core+b.trit)
    assert all(proj(p,s)==bytes(range(12)) for p in a.trit+b.core)
    assert all(p[:24]==bytes(range(24)) for p in a.trit+b.trit)
    assert all(p[24:36]==solved[24:36] for p in a.core+b.core)
    assert len({act(solved[:24],p) for p in bc})==11520
    ati=[proj(p,t) for p in a.trit]
    ate=[proj(p,edge) for p in a.trit]
    bts=[proj(p,s) for p in b.trit]
    bte=[proj(p,edge) for p in b.trit]
    bsi=[inv(p) for p in bts]
    bct=[proj(p,t) for p in b.core]
    binv=[inv(p) for p in bc]
    # For each right trit and price threshold, the disallowed core indices.
    bad=[[tuple(c for c in range(11520) if b.depth[81*c+j]>d)
          for d in range(12)] for j in range(81)]
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets=[bytes.fromhex(o['representative']) for r in plan['rows']
             for o in r['color_orbits']]
    assert len(set(targets))==24
    selected=list(range(24)) if args.slice is None else [args.slice]
    assert all(0<=i<24 for i in selected)
    anchors={}
    for fi,f in enumerate(frames):
        anchors.setdefault(f,(fi,()))
        if args.depth:
            for m in range(16):
                x=play(f,[m])
                anchors.setdefault(x,(fi,(m,)))
    records=[{} for _ in targets]
    nrec=Counter()
    for x,(fi,w) in anchors.items():
        gf=b.visible[x[:24]]
        xs=bytes(x[i] for i in s);xt=bytes(x[i] for i in t);xe=x[24:36]
        lookup=defaultdict(list)
        for c,p in enumerate(ac):lookup[act(xs,p)].append(c)
        # The edge and second-palette projections are independent of
        # the right core; the latter is absorbed into the corner action.
        edges=[[act(act(xe,p),q) for q in bte] for p in ate]
        midt=[act(xt,p) for p in ati]
        for sid in selected:
          z=targets[sid]; table=records[sid]
          for tb in range(81):
            pre=act(z,bsi[tb])
            for ca in lookup.get(pre,()):
              g0=mul(bc[gf],acorner[ca])
              gi=inv(g0)
              back_index=bindex[gi]
              undo_t=bct[back_index]
              for ta in range(81):
                nrec[sid]+=1
                y=act(midt[ta],undo_t)
                key=edges[ta][tb]+y
                da=a.depth[81*ca+ta]
                remaining=min(11,21-len(w)-da)
                assert 0<=remaining<=11
                old=table.get(key)
                if old is not None and not old[1]:continue
                # g is the complete corner action. For this record,
                # the right core is g0^-1*g, so each bad g is unique.
                if old is None:
                    missing={bindex[mul(g0,bc[c])] for c in bad[tb][remaining]}
                    table[key]=([(fi,w,ca,ta,tb)],missing)
                else:
                    missing={g for g in old[1]
                             if b.depth[81*bindex[mul(gi,bc[g])]+tb]>remaining}
                    if missing!=old[1]:
                        old[0].append((fi,w,ca,ta,tb))
                        table[key]=(old[0],missing)
    elapsed=monotonic()-start
    rows=[];raw=[];samples=[];rng=random.Random(41421)
    for sid in selected:
        table=records[sid]
        total23=len(table)*11520
        missing=sum(len(v[1]) for v in table.values())
        total21=total23-missing
        rows.append(dict(slice=sid,keys=len(table),candidate_records=nrec[sid],
                         states21=total21,states23=total23,missing21_in_family=missing))
        for key,(rs,miss) in sorted(table.items()):
            raw.append(json.dumps([sid,key.hex(),
                [[fi,''.join(format(m,'x') for m in w),ca,ta,tb]
                 for fi,w,ca,ta,tb in rs],sorted(miss)],
                separators=(',',':'))+'\n')
        keys=list(table)
        for key in rng.sample(keys,min(4,len(keys))):
            rs,miss=table[key]
            # Test a 23 member and, when present, a 21 member.
            for budget in (21,23):
                g=rng.randrange(11520)
                if budget==21:
                    if len(miss)==11520:continue
                    while g in miss:g=rng.randrange(11520)
                for fi,w,ca,ta,tb in rs:
                    x=play(frames[fi],w)
                    gf=b.visible[x[:24]]
                    g0=mul(bc[gf],acorner[ca])
                    cb=bindex[mul(inv(g0),bc[g])]
                    path=list(w)+a.path(81*ca+ta)+b.path(81*cb+tb)
                    if len(path)>budget:continue
                    state=play(frames[fi],path)
                    assert state[:24]==act(solved[:24],bc[g])
                    assert state[24:36]+act(bytes(state[i] for i in t),inv(bct[g]))==key
                    assert bytes(state[i] for i in s)==targets[sid]
                    check(state,undo(path),budget)
                    samples.append(dict(slice=sid,budget=budget,state=state.hex(),
                        solution=''.join(format(m,'x') for m in undo(path))))
                    break
                else:raise AssertionError('no priced witness')
    tag='all' if args.slice is None else str(args.slice)
    stem=ROOT/f'results/global-checker-paid-pair-d{args.depth}-{tag}'
    payload=''.join(raw).encode()
    Path(str(stem)+'.jsonl.gz').write_bytes(gzip.compress(payload,mtime=0))
    result=dict(depth=args.depth,order='A then B',anchors=len(anchors),
        population_per_slice=1019744590233600000,rows=rows,
        states21=sum(r['states21'] for r in rows),states23=sum(r['states23'] for r in rows),
        ledger_sha256=hashlib.sha256(payload).hexdigest(),
        samples=samples,search_seconds=round(elapsed,3),
        total_seconds=round(monotonic()-start,3),
        scope='Exact union for this grammar, on literal disjoint named S0 slices; '
              'no novelty against other catalogues or unrestricted distance claim.')
    Path(str(stem)+'.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('anchors','states21','states23',
        'search_seconds','total_seconds','ledger_sha256')},indent=2))
if __name__=='__main__':main()
