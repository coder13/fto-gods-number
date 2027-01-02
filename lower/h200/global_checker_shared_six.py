"""Shared fixed-edge / fixed-palette six-run atlas, frame zero, A first.

Native transporter search is adapted from the independently reviewed join.
The tuple shortlist is ranked by edge-only price. No claim of six-run
completeness is made for the truncated shortlist.
"""
import argparse, gzip, hashlib, json, struct, subprocess, tempfile
from collections import Counter,defaultdict
from pathlib import Path
from random import Random
from time import monotonic
from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_five_run_join import Transport
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_adaptive_stripe import palettes
from model import solved,step,play,undo,rotations
from extend23 import check

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--queries',type=int,default=8)
    ap.add_argument('--tuples',type=int,default=16)
    ap.add_argument('--out',type=Path,default=Path('results/global-checker-shared-six.json'))
    ap.add_argument('--ledger',type=Path,default=Path('results/global-checker-shared-six.tsv.gz'))
    ap.add_argument('--reference',action='store_true',help='compare first sampled and nonfree queries to direct-core native join')
    args=ap.parse_args()
    assert 1<=args.queries<=256 and 1<=args.tuples<=64
    start=monotonic()
    a,b=End(A),End(B)
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    fixed=bytes(colors[0].index(v) for v in bytes.fromhex(
        [o['representative'] for row in plan['rows'] for o in row['color_orbits']][12]))
    edge=bytes.fromhex('201b18231c1d1e1f1a212219')
    # The first 256 are fixed before any search, then nonfree controls.
    universe=list(palettes())
    sample=Random(20270102).sample(universe,256)[:args.queries]
    with tempfile.TemporaryDirectory(prefix='fto-shared-six-') as tmp:
        tmp=Path(tmp)
        trs=[]
        with (tmp/'tables').open('wb') as out:
            for s,(end,opp) in enumerate(((a,b),(b,a))):
                tr=Transport(end,S[s]);trs.append(tr)
                out.write(end.depth)
                out.write(b''.join(tr.core))
                out.write(b''.join(proj(p,S[s]) for p in opp.trit))
                out.write(enc(solved,s))
                out.write(struct.pack('<I',len(tr.stab)))
                for group in tr.stab:
                    out.write(struct.pack('<I',len(group)))
                    out.write(b''.join(group))
                for x,(o,t) in tr.which.items():
                    z=sum(v<<(2*i) for i,v in enumerate(x))
                    out.write(struct.pack('<IHH',z,o,tr.index[t]))
                if s==1:
                    nonfree=[p for p in universe if len(tr.stab[tr.which[p][0]])>1]
        sample+=nonfree[:4]
        assert len(set(sample))==len(sample)
        # Generate every matching edge tuple, rank by lower bound, retain
        # a deterministic bounded prefix. Frame zero, A then B.
        ed=tuple(range(24,36))
        at=[proj(p,ed) for p in a.trit];bt=[proj(p,ed) for p in b.trit]
        am=[min(a.depth[81*c+t] for c in range(11520)) for t in range(81)]
        bm=[min(b.depth[81*c+t] for c in range(11520)) for t in range(81)]
        suffix=defaultdict(list)
        for l,q in enumerate(bt):
          for m,p in enumerate(at):
            qp=mul(q,p)
            for n,r in enumerate(bt):
                suffix[mul(qp,r)].append((bm[l]+am[m]+bm[n],l,m,n))
        e=bytes(v-24 for v in edge)
        matches=[]
        for i,p in enumerate(at):
          for j,q in enumerate(bt):
            pq=mul(p,q)
            for k,r in enumerate(at):
              key=mul(inv(mul(pq,r)),e)
              for cost,l,m,n in suffix.get(key,()):
                d=am[i]+bm[j]+am[k]+cost
                if d<=23:matches.append((d,(i,j,k,l,m,n)))
        matches.sort()
        tuples=[t for _,t in matches[:args.tuples]]
        del suffix,matches
        with (tmp/'input').open('wb') as out:
            out.write(fixed)
            out.write(struct.pack('<ii',len(sample),len(tuples)))
            out.write(b''.join(sample))
            for t in tuples:out.write(bytes(t))
            out.write(solved[:24])
            for end in (a,b):out.write(b''.join(p[:24] for p in end.core))
        setup=monotonic()-start
        exe=tmp/'join'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_suffix('.cpp')),'-o',str(exe)],check=True)
        compile_seconds=monotonic()-setup-start
        run=monotonic()
        proc=subprocess.run([str(exe),str(tmp/'tables'),str(tmp/'input')],cwd=tmp,
                         capture_output=True,text=True,check=True,timeout=45)
        native=monotonic()-run
        verify_start=monotonic()
        counts={D:[set() for _ in sample] for D in (21,23)}
        prices=[{} for _ in sample]
        replays=0; verified=0; lines=[]
        # Compose labelled permutations independently of the center transporter.
        # This checks every retained row; geometric move replay below checks
        # a deterministic subset, including nonfree controls.
        core=[a.core,b.core]; trit=[a.trit,b.trit]; ends=[a,b]
        seen=set()
        for line in (tmp/'shared-six.tsv').read_text().splitlines():
            qi,ci,d,ti,*c=map(int,line.split())
            assert len(c)==6 and (qi,ci) not in seen
            seen.add((qi,ci)); t=tuples[ti]
            perm=bytes(range(60)); cost=0
            for j,(cc,tt) in enumerate(zip(c,t)):
                side=j%2
                perm=mul(mul(perm,core[side][cc]),trit[side][tt])
                cost+=ends[side].depth[81*cc+tt]
            state=step(solved,perm)
            assert cost==d<=23 and state[24:36]==edge
            assert enc(state,0)==fixed and enc(state,1)==sample[qi]
            assert state[:24]==step(solved,a.core[ci])[:24]
            verified+=1
            prices[qi][ci]=d
            lines.append(line+'\n')
            if qi in (0,1,args.queries,args.queries+1) and ci%257==0:
                word=[]
                for j,(cc,tt) in enumerate(zip(c,t)):
                    word+=ends[j%2].path(81*cc+tt)
                assert len(word)==d
                check(state,undo(word),23);replays+=1
        raw=''.join(lines).encode()
        args.ledger.parent.mkdir(parents=True,exist_ok=True)
        args.ledger.write_bytes(gzip.compress(raw,mtime=0))
        verify_seconds=monotonic()-verify_start
        ref_start=monotonic()
        if args.reference:
            ref=tmp/'reference'
            subprocess.run(['c++','-O3','-std=c++17','-DFIRST_ONLY',
                            str(Path(__file__).with_suffix('.cpp')),'-o',str(ref)],check=True)
            for qi in (0,args.queries):
                subprocess.run([str(ref),str(tmp/'tables'),str(tmp/'input'),str(qi)],
                               cwd=tmp,capture_output=True,check=True,timeout=30)
                refprice={int(v[1]):int(v[2]) for v in
                          (line.split() for line in (tmp/'reference.tsv').read_text().splitlines())}
                assert refprice==prices[qi],(qi,len(refprice),len(prices[qi]))
        reference_seconds=monotonic()-ref_start
        prior_start=monotonic()
        # Compare against the previously frozen two-run mixed grammar on
        # exactly the same physical states and budgets.
        from global_checker_disjoint_sheets import prefixes
        from global_checker_mixed_sheet_union import SEAMS
        from global_checker_adaptive_stripe import action
        ta,tb=trs
        ci_by_visible={step(solved,p)[:24]:i for i,p in enumerate(a.core)}
        ac=[p[:24] for p in a.core];bc=[p[:24] for p in b.core]
        corner={step(solved,p)[:24]:p[:24] for p in a.core}
        seam=[play(bytes(range(60)),w) for w in SEAMS]
        post={(s,j):mul(proj(u,S[0]),proj(b.trit[j],S[0]))
              for s,u in enumerate(seam) for j in range(81)}
        pairs=[]
        te=lambda x:bytes(v-24 for v in x[24:36])
        for u in seam:
            index=defaultdict(list)
            for i,p in enumerate(a.trit):
                for j,q in enumerate(b.trit):
                    index[mul(mul(te(p),te(u)),te(q))].append((i,j))
            pairs.append(index)
        entries=[]
        for x,w in prefixes(3):
            oid,tx=ta.which[enc(x,0)]
            rel=mul(inv(te(x)),bytes(v-24 for v in edge))
            for s,u in enumerate(seam):
                for i,j in pairs[s].get(rel,()):
                    oy,ty=ta.which[action(fixed,inv(post[s,j]))]
                    if oy!=oid:continue
                    for h in ta.stab[oid]:
                        c=ta.index[mul(mul(inv(tx),h),ty)]
                        word=tuple(w)+tuple(a.path(81*c+i))+tuple(SEAMS[s])
                        z=play(solved,word)
                        oid1,t1=tb.which[enc(z,1)]
                        cp=mul(mul(corner[x[:24]],ac[c]),u[:24])
                        entries.append((enc(z,1),t1,oid1,cp,j,len(word)))
        byorbit=defaultdict(list)
        for e in entries:byorbit[e[2]].append(e)
        prior=[{} for _ in sample]
        for qi,pal in enumerate(sample):
            oid,t=tb.which[pal]
            for base,transport,_,cp,j,cost in byorbit[oid]:
                for h in tb.stab[oid]:
                    d=tb.index[mul(mul(inv(transport),h),t)]
                    visible_corner=step(solved[:24],mul(cp,bc[d]))
                    ci=ci_by_visible[visible_corner]
                    price=cost+b.depth[81*d+j]
                    if price<=23:prior[qi][ci]=min(price,prior[qi].get(ci,255))
        overlap={}
        for D in (21,23):
            overlap[str(D)]={}
            for label,subset in (('sample',slice(0,args.queries)),
                                 ('nonfree',slice(args.queries,None))):
                old=[{c for c,d in row.items() if d<=D} for row in prior[subset]]
                new=[{c for c,d in row.items() if d<=D} for row in prices[subset]]
                overlap[str(D)][label]=dict(prior=sum(map(len,old)),six=sum(map(len,new)),
                    intersection=sum(len(x&y) for x,y in zip(old,new)),
                    added=sum(len(y-x) for x,y in zip(old,new)),
                    union=sum(len(x|y) for x,y in zip(old,new)))
        prior_seconds=monotonic()-prior_start

        for qi,row in enumerate(prices):
            for ci,d in row.items():
                for D in counts:
                    if d<=D:counts[D][qi].add(ci)
        def summarize(rows):
            sizes=list(map(len,rows))
            return dict(palettes=len(sizes),nonempty=sum(bool(x) for x in sizes),
                        distinct=sum(sizes),min=min(sizes),max=max(sizes))
        result=dict(edge=edge.hex(),fixed_palette=fixed.hex(),frame=0,order='ABABAB',
            seed=20270102,queries=[p.hex() for p in sample],nonfree_controls=4,
            tuples=tuples,tuple_selection='lowest edge-price tuples, lexicographic ties',
            sample={str(d):summarize(v[:args.queries]) for d,v in counts.items()},
            nonfree={str(d):summarize(v[args.queries:]) for d,v in counts.items()},
            full_permutation_verified=verified,dual_replayed=replays,
            reference_checked=('first sampled and first nonfree' if args.reference else False),overlap=overlap,
            ledger_sha256=hashlib.sha256(raw).hexdigest(),native_log=proc.stderr.strip(),
            setup_seconds=round(setup,3),compile_seconds=round(compile_seconds,3),
            native_seconds=round(native,3),verify_seconds=round(verify_seconds,3),
            reference_seconds=round(reference_seconds,3),prior_seconds=round(prior_seconds,3),
            total_seconds=round(monotonic()-start,3),
            scope='Exact only for selected edge tuples, frame, order and sampled palettes. '
                  'No claim of unrestricted distance or whole-slice coverage.')
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(json.dumps(result,indent=2)+'\n')
        return result

if __name__=='__main__':
    result=main()
    print(json.dumps({k:v for k,v in result.items() if k not in ('queries','tuples')},indent=2))
