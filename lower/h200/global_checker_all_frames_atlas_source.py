"""Diagonal B-core quotient for six-run prefix transfer.

The B core acts freely on (B palette, corner permutation), even if the
palette alone has a stabilizer. This joins nonfree and free cases without
separate transport choices. Input is the frozen six-run positive ledger.
"""
import argparse,gzip,hashlib,json,struct,subprocess,tempfile
from collections import Counter,defaultdict
from pathlib import Path
from random import Random
from time import monotonic
from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_adaptive_stripe import action
from model import solved,step,play,undo,frames
from extend23 import check

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--execute',action='store_true')
    ap.add_argument('--out',type=Path,default=Path('results/global-checker-all-frames-atlas-source.json'))
    args=ap.parse_args();start=monotonic()
    stem='global-checker-shared-six-8x32'
    D=Path('results')
    meta=json.loads((D/(stem+'.json')).read_text())
    a,b=End(A),End(B)
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    bc=[p[:24] for p in b.core];bi={p:i for i,p in enumerate(bc)}
    assert len(bi)==11520 and {p[:24] for p in a.core}==set(bi)
    # For each prefix, the last trit is commuted before the final core.
    # Its cost remains charged with that core. Normalize the corner to
    # identity by applying the inverse of the prefix's corner action.
    prefixes=set();digest=hashlib.sha256()
    with gzip.open(D/(stem+'.tsv.gz'),'rb') as f:
        for line in f:
            digest.update(line)
            qi,ci,d,ti,*cs=map(int,line.split())
            prefixes.add((ti,*cs[:5]))
    assert digest.hexdigest()==meta['ledger_sha256']
    # (q, P, n) -> cheapest prefix. q is a balanced physical B palette.
    recipes={}
    for key in sorted(prefixes):
        ti,*cs=key;ts=meta['tuples'][ti]
        p=bytes(range(60));cost=0
        for j,(c,t) in enumerate(zip(cs,ts)):
            end=(a,b)[j%2]
            p=mul(mul(p,end.core[c]),end.trit[t])
            cost+=end.depth[81*c+t]
        p=mul(p,b.trit[ts[5]])
        x=step(solved,p)
        assert x[24:36].hex()==meta['edge'] and enc(x,0).hex()==meta['fixed_palette']
        P=bi[p[:24]]
        # Project the B core to its own palette sites.
        q=action(enc(x,1),inv(proj(b.core[P],S[1])))
        key2=(q,P,ts[5])
        if key2 not in recipes or cost<recipes[key2][0]:
            recipes[key2]=(cost,(0,*key))
    # Add the cost-improving prefixes of the other eleven goal frames.
    frame_report=json.loads((D/'global-checker-six-frames.json').read_text())
    frame_digest=hashlib.sha256()
    with gzip.open(D/frame_report['diagonal']['recipes_file'],'rb') as f:
        for line in f:
            frame_digest.update(line)
            qp,P,n,cost,fi,ti,*cs=map(int,line.split())
            q=bytes((qp>>(2*i))&3 for i in range(12))
            key=(fi,ti,*cs[:5])
            old=recipes.get((q,P,n))
            if old is None or cost<old[0]:
                recipes[q,P,n]=(cost,key)
    assert frame_digest.hexdigest()==frame_report['diagonal']['recipes_sha256']
    setup=monotonic()-start
    minc=[min(b.depth[81*c+n] for c in range(11520)) for n in range(81)]
    maxc=[max(b.depth[81*c+n] for c in range(11520)) for n in range(81)]
    (q0,P0,n0),(cost0,key0)=min(recipes.items(),
        key=lambda kv:(kv[1][0]+minc[kv[0][2]],kv[0]))
    last0=next(c for c in range(11520) if b.depth[81*c+n0]==minc[n0])
    fi0,ti0,*cs0=key0
    ts0=meta['tuples'][ti0] if fi0==0 else frame_report['reports'][fi0-1]['selected_tuples'][ti0]
    word0=[]
    for j,(c,t) in enumerate(zip(cs0,ts0)):
        word0+=(a,b)[j%2].path(81*c+t)
    word0+=b.path(81*last0+n0)
    x0=play(frames[fi0],word0)
    assert len(word0)==cost0+minc[n0] and x0[24:36].hex()==meta['edge']
    assert enc(x0,0).hex()==meta['fixed_palette']
    check(x0,undo(word0),len(word0))
    eligible={d:{k:v for k,v in recipes.items() if v[0]+minc[k[2]]<=d}
              for d in (17,23)}
    shifts={(P,n,min(11,d-cost)) for d,rs in eligible.items()
            for (q,P,n),(cost,key) in rs.items()}
    allowed={(n,lim):[c for c in range(11520) if b.depth[81*c+n]<=lim]
             for n,lim in {(n,l) for P,n,l in shifts}}
    work=sum(len(allowed[n,l]) for P,n,l in shifts)
    result=dict(source=stem,source_sha256=digest.hexdigest(),prefixes=len(prefixes),
        minimum_diagonal_price=min(cost+minc[n] for (q,P,n),(cost,key) in recipes.items()),
        minimum_diagonal_witness=word0,minimum_diagonal_frame=fi0,
        additional_frame_recipes_sha256=frame_digest.hexdigest(),
        distinct_recipes=len(recipes),normalized_palettes=len({q for q,P,n in recipes}),
        eligible={str(d):dict(recipes=len(rs),palettes=len({q for q,P,n in rs}),
                  universal_recipes=sum(cost+maxc[n]<=d for (q,P,n),(cost,key) in rs.items()))
                  for d,rs in eligible.items()},
        shift_masks=len(shifts),group_translations=work,setup_seconds=round(setup,3))
    if args.execute and work<=100_000_000:
        # Stream the quotient buckets through a bounded native bitset union.
        # Source endpoints are independently normalized and checked against
        # the computed masks at their recorded price.
        tests=defaultdict(dict)
        ac=[p[:24] for p in a.core]
        ac_to_b=[bi[p] for p in ac]
        queries=[bytes.fromhex(p) for p in meta['queries']]
        bp=[proj(p,S[1]) for p in b.core]
        ibp=[inv(p) for p in bp]
        with gzip.open(D/(stem+'.tsv.gz'),'rt') as f:
            for line in f:
                qi,ci,d,*_=map(int,line.split())

                if d>17:continue
                g=ac_to_b[ci];q=action(queries[qi],ibp[g])
                assert g not in tests[q]
                tests[q][g]=d
        assert set(tests)<=set(q for q,P,n in recipes)
        pack=lambda q:sum(v<<(2*i) for i,v in enumerate(q))
        grouped=defaultdict(list)
        for (q,P,n),(cost,key) in recipes.items():grouped[q].append((P,n,cost))
        with tempfile.TemporaryDirectory(prefix='fto-diagonal-') as tmp:
            tmp=Path(tmp)
            with (tmp/'in').open('wb') as f:
                f.write(b''.join(bc));f.write(b.depth)
                f.write(struct.pack('<i',len(grouped)))
                for q,rs in sorted(grouped.items(),key=lambda x:pack(x[0])):
                    ts=tests.get(q,{})
                    f.write(struct.pack('<Iii',pack(q),len(rs),len(ts)))
                    for P,n,cost in rs:f.write(struct.pack('<HBB',P,n,cost))
                    for g,cost in ts.items():f.write(struct.pack('<HBB',g,cost,0))
            exe=tmp/'union'
            subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_name('global_checker_normalizer_source.cpp')),
                            '-o',str(exe)],check=True)
            run=monotonic()
            proc=subprocess.run([str(exe),str(tmp/'in'),str(tmp/'out')],
                                capture_output=True,text=True,check=True,timeout=60)
            native=monotonic()-run
            counts=[tuple(map(int,line.split())) for line in (tmp/'out').read_text().splitlines()]
        assert len(counts)==len(grouped)
        hist={d:Counter() for d in (17,23)}
        for q,c17,c23 in counts:
            assert 0<=c17<=c23<=11520
            hist[17][c17]+=1;hist[23][c23]+=1
        raw=''.join(f'{q}\t{c17}\t{c23}\n' for q,c17,c23 in counts).encode()
        countpath=Path(str(args.out.with_suffix(''))+'-counts.tsv.gz')
        countpath.write_bytes(gzip.compress(raw,mtime=0))
        result.update(executed=True,native_seconds=round(native,3),native_log=proc.stderr.strip(),
            source_endpoints_checked=sum(map(len,tests.values())),
            counts_file=countpath.name,counts_sha256=hashlib.sha256(raw).hexdigest(),
            budgets={})
        low_hist=list(map(int,proc.stderr.split('low_hist=')[1].splitlines()[0].split(',')))
        assert len(low_hist)==18 and sum(low_hist)==sum(k*n for k,n in hist[17].items())
        result['minimum_price_histogram_through_17']=low_hist
        for d,h in hist.items():
            h[0]+=369600-len(grouped)
            total=sum(k*n for k,n in h.items())
            result['budgets'][str(d)]=dict(states=total,holes=369600*11520-total,
                complete_normalized_palettes=h[11520],nonempty_normalized_palettes=369600-h[0],
                min_corners=min(h),max_corners=max(h),histogram=dict(sorted(h.items())))
    else:
        result['executed']=False
        result['reason']='Preflight only' if not args.execute else 'Translation cap exceeded'
    result['scope']='All recorded prefixes, one fixed edge and A palette, frame 0 ABABAB. Native quotient, not unrestricted coverage.'
    result['total_seconds']=round(monotonic()-start,3)
    args.out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='budgets'},indent=2))
if __name__=='__main__':main()
