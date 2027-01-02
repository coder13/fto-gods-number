"""Depth-four target-first atlas across all 24 named slices, one fixed edge.

The final B core is priced in the same diagonal coordinates used by the
recorded atlas. This is a selected family, not an unrestricted slice solve.
"""
from collections import Counter,defaultdict
import argparse,gzip,hashlib,json,struct,subprocess,tempfile
from pathlib import Path
from time import monotonic
from global_checker_disjoint_sheets import prefixes
from global_checker_five_run_join import Transport,action
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_mixed_sheet_union import SEAMS
from global_checker_route import A,B,End
from extend23 import check
from model import solved,step,play,undo

D=Path(__file__).resolve().parent/'results'
def pack(q):return sum(v<<(2*i) for i,v in enumerate(q))

def main():
    start=monotonic()
    a,b=End(A),End(B)
    ta=Transport(a,S[0])
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    bc=[p[:24] for p in b.core];bi={p:i for i,p in enumerate(bc)}
    corner={step(solved,p)[:24]:p[:24] for p in a.core}
    assert len(bi)==len(corner)==11520
    plan=json.loads((D/'global-checker-guard-selected-slices.json').read_text())
    targets=[bytes(colors[0].index(v) for v in bytes.fromhex(o['representative']))
             for row in plan['rows'] for o in row['color_orbits']]
    assert len(targets)==24
    edge=bytes.fromhex('201b18231c1d1e1f1a212219')
    te=lambda x:bytes(v-24 for v in x[24:36])
    seam=[play(bytes(range(60)),w) for w in SEAMS]
    post={(si,j):mul(proj(u,S[0]),proj(b.trit[j],S[0]))
          for si,u in enumerate(seam) for j in range(81)}
    match=defaultdict(list)
    for si in range(len(seam)):
        for j in range(81):
            for sid,target in enumerate(targets):
                oid,ty=ta.which[action(target,inv(post[si,j]))]
                match[si,j,oid].append((sid,ty))
    edgepairs=[]
    for u in seam:
        idx=defaultdict(list)
        for i,p in enumerate(a.trit):
            for j,q in enumerate(b.trit):
                idx[mul(mul(te(p),te(u)),te(q))].append((i,j))
        edgepairs.append(idx)
    recipes={}
    candidate_count=Counter()
    for x,w in prefixes(4):
        oid,tx=ta.which[enc(x,0)]
        rel=mul(inv(te(x)),bytes(v-24 for v in edge))
        for si in range(len(seam)):
            for i,j in edgepairs[si].get(rel,()):
                for sid,ty in match[si,j,oid]:
                    # Nonfree active palettes have several valid transporters.
                    for h in ta.stab[oid]:
                        c=ta.index[mul(mul(inv(tx),h),ty)]
                        word=tuple(w)+tuple(a.path(81*c+i))+tuple(SEAMS[si])
                        z=play(solved,word);y=step(z,b.trit[j])
                        assert y[24:36]==edge and enc(y,0)==targets[sid]
                        P=bi[corner[z[:24]]]
                        q=action(enc(y,1),inv(proj(b.core[P],S[1])))
                        k=(sid,q,P,j)
                        candidate_count[sid]+=1
                        if k not in recipes or len(word)<recipes[k][0]:
                            recipes[k]=(len(word),word)
    setup=monotonic()-start
    minc=[min(b.depth[81*c+n] for c in range(11520)) for n in range(81)]
    shifts={(P,n,min(11,d-cost)) for (sid,q,P,n),(cost,w) in recipes.items()
            for d in (21,23) if cost+minc[n]<=d}
    hist=[Counter(b.depth[81*c+n] for c in range(11520)) for n in range(81)]
    work=sum(sum(v for k,v in hist[n].items() if k<=lim) for P,n,lim in shifts)
    assert work<=100_000_000, ('translation cap',work)
    # One key encodes a literal slice and a 24-bit normalized palette.
    grouped=defaultdict(list)
    for (sid,q,P,n),(cost,w) in recipes.items():
        grouped[(sid<<24)|pack(q)].append((P,n,cost))
    with tempfile.TemporaryDirectory(prefix='fto-atlas-slices-') as td:
        td=Path(td)
        with (td/'in').open('wb') as f:
            f.write(b''.join(bc));f.write(b.depth);f.write(struct.pack('<i',len(grouped)))
            for q,rs in sorted(grouped.items()):
                f.write(struct.pack('<Iii',q,len(rs),0))
                for P,n,cost in rs:f.write(struct.pack('<HBB',P,n,cost))
        subprocess.run(['c++','-O3','-std=c++17',
                        str(Path(__file__).with_name('global_checker_six_diagonal.cpp')),
                        '-o',str(td/'union')],check=True,timeout=30)
        tick=monotonic()
        proc=subprocess.run([str(td/'union'),str(td/'in'),str(td/'out')],
                             capture_output=True,text=True,check=True,timeout=60)
        native=monotonic()-tick
        counts=[tuple(map(int,l.split())) for l in (td/'out').read_text().splitlines()]
    sums={sid:[0,0] for sid in range(24)}
    for key,u,v in counts:
        sid=key>>24
        assert sid in sums and 0<=u<=v<=11520
        sums[sid][0]+=u;sums[sid][1]+=v
    # Independent Python union of every final core. Check each normalized
    # bucket against the native counts before summing across literal slices.
    assert all(p[i]==i for p in b.core for i in (*range(24,36),*S[0]))
    assert all(p[:24]==bytes(range(24)) for p in b.trit)
    masks={}
    for (sid,q,P,n),(cost,word) in recipes.items():
        key=(sid<<24)|pack(q)
        m=masks.setdefault(key,[0,0])
        for d in range(11520):
            price=cost+b.depth[81*d+n]
            if price>23:continue
            g=bi[mul(bc[P],bc[d])]
            m[1]|=1<<g
            if price<=21:m[0]|=1<<g
    assert len(masks)==len(counts)
    for key,u,v in counts:
        assert (u,v)==tuple(x.bit_count() for x in masks[key])
    replays=0
    # Replay an affordable representative for every retained recipe.
    for (sid,q,P,n),(cost,word) in sorted(recipes.items()):
        last=min(range(11520),key=lambda c:b.depth[81*c+n])
        path=list(word)+b.path(81*last+n)
        if len(path)>23:continue
        x=play(solved,path)
        assert len(path)==cost+b.depth[81*last+n]
        assert x[24:36]==edge and enc(x,0)==targets[sid]
        g=bi[corner[x[:24]]]
        assert g==bi[mul(bc[P],bc[last])]
        assert action(enc(x,1),inv(proj(b.core[g],S[1])))==q
        check(x,undo(path),23);replays+=1
    baseline=json.loads((D/'global-checker-six-frames.json').read_text())['diagonal']['states']
    union12=json.loads((D/'global-checker-palette-atlas-depth4.json').read_text())['budgets']
    old={(12,edge.hex())}
    for name in ('global-checker-six-transfer.json','global-checker-normalizer.json'):
        old.update((r['slice'],r['edge']) for r in json.loads((D/name).read_text())['routes'])
    with gzip.open(D/'global-checker-six-trit-counts.tsv.gz','rt') as f:
        old.update((int(s),e) for s,e,*_ in map(str.split,f))
    assert all((sid,edge.hex()) not in old for sid in range(24) if sid!=12)
    marginal={str(sid):{'21':v[0],'23':v[1]} for sid,v in sums.items() if sid!=12}
    marginal['12']={str(d):union12[str(d)]['states']-baseline[str(d)] for d in (21,23)}
    assert all(v>=0 for m in marginal.values() for v in m.values())
    raw=''.join(f'{q}\t{u}\t{v}\n' for q,u,v in counts).encode()
    (D/'global-checker-palette-atlas-slices-counts.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    recipe_raw=''.join(
        f'{sid}\t{q.hex()}\t{P}\t{n}\t{cost}\t'+
        ''.join(format(m,'x') for m in word)+'\n'
        for (sid,q,P,n),(cost,word) in sorted(recipes.items())).encode()
    (D/'global-checker-palette-atlas-slices-recipes.tsv.gz').write_bytes(
        gzip.compress(recipe_raw,mtime=0))
    result=dict(edge=edge.hex(),prefix_depth=4,recipes=len(recipes),candidate_counts=candidate_count,
        standalone={str(s):{'21':v[0],'23':v[1]} for s,v in sums.items()},
        marginal_vs_selected_buckets=marginal,
        marginal_total={str(d):sum(v[str(d)] for v in marginal.values()) for d in (21,23)},
        slice12_union={str(d):union12[str(d)]['states'] for d in (21,23)},
        translations_bound=work,dual_replays=replays,python_union_buckets=len(masks),
        native_seconds=round(native,3),
        setup_seconds=round(setup,3),total_seconds=round(monotonic()-start,3),
        counts_sha256=hashlib.sha256(raw).hexdigest(),
        recipes_sha256=hashlib.sha256(recipe_raw).hexdigest(),native_log=proc.stderr.strip(),
        scope='All 24 named slices at one literal edge. Slice 12 uses exact union with '
              'the twelve-frame diagonal atlas. Other slices are disjoint by fixed edge '
              'from the named selected ledgers only. Historical overlap unknown.')
    (D/'global-checker-palette-atlas-slices.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('recipes','marginal_total','slice12_union',
        'dual_replays','setup_seconds','native_seconds','total_seconds')},indent=2))
if __name__=='__main__':main()
