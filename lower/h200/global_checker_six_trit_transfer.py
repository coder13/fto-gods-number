"""Transfer verified prefixes by varying the final B trit.

The last B core fixes the edge and the fixed palette. The bounded pilot
uses the cheapest 64 prefixes plus one per original final trit. A projection
filter retains only named palettes after paired symmetry. The diagonal
union is exact for the retained recipes and final B cores.
"""
import gzip
import hashlib
import json
import struct
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path
from time import monotonic

from extend23 import check, rename
from global_checker_adaptive_stripe import action
from global_checker_guard_slice_seeds import S, transform
from global_checker_interleaved_fiber import inv, mul, proj
from global_checker_route import A, B, End
from model import frames, group_actions, identity, play, solved, step, undo

ROOT=Path(__file__).resolve().parent
D=ROOT/'results'


def main():
    start=monotonic()
    report=json.loads((D/'global-checker-six-frames.json').read_text())
    meta=json.loads((D/(report['source']+'.json')).read_text())
    raw=gzip.decompress((D/report['diagonal']['recipes_file']).read_bytes())
    assert hashlib.sha256(raw).hexdigest()==report['diagonal']['recipes_sha256']
    rows=[tuple(map(int,l.split())) for l in raw.splitlines()]
    # The recorded key includes the last trit. Prefix identity does not.
    prefixes={}; original_trit={}
    for q,P,n,cost,fi,ti,*cs in rows:
        key=(fi,ti,*cs)
        if key in prefixes: assert prefixes[key]==cost
        prefixes[key]=cost
        if key in original_trit: assert original_trit[key]==n
        original_trit[key]=n
    ordered=sorted(prefixes,key=lambda k:(prefixes[k],k))
    by_trit={}
    for key in ordered: by_trit.setdefault(original_trit[key],key)
    selected=sorted(set(ordered[:64]) | set(by_trit.values()),
                    key=lambda k:(prefixes[k],k))
    a,b=End(A),End(B); ends=(a,b)
    bc=[p[:24] for p in b.core]
    visible={step(solved[:24],p):i for i,p in enumerate(bc)}
    bp=[inv(proj(p,S[1])) for p in b.core]
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    edge=bytes.fromhex(meta['edge']); fixed=bytes.fromhex(meta['fixed_palette'])
    prior_buckets={(12,edge)}
    transfer=json.loads((D/'global-checker-six-transfer.json').read_text())
    prior_buckets.update((r['slice'],bytes.fromhex(r['edge'])) for r in transfer['routes'])
    plan=json.loads((D/'global-checker-guard-selected-slices.json').read_text())
    named=[bytes.fromhex(o['representative']) for row in plan['rows'] for o in row['color_orbits']]
    group=[(p,c) for p,c in group_actions() if {p[i] for i in S[0]}==set(S[0])]
    assert len(group)==288
    from model import moves
    bm={moves[m] for m in b.moves}
    for p,c in group:
        ip=inv(p)
        assert {mul(ip,mul(m,p)) for m in bm}==bm
    inverse=inv
    inverses=[(inverse(p),inverse(c)) for p,c in group]
    canonical={}
    for sid,r in enumerate(named):
        base=dict(zip(S[0],r))
        for gi,(p,c) in enumerate(group):
            v=bytes(c[base[p[i]]] for i in S[0])
            if v in canonical: assert canonical[v][0]==sid
            else: canonical[v]=(sid,gi)
    # For fixed original and replacement trits, the edge and S[0] palette
    # depend only on the original fixed projection. Filter before rebuilding
    # full prefixes. The other sites do not affect these projections.
    base=bytearray(solved)
    colors0=colors[0]
    for i,v in zip(S[0],fixed):base[i]=colors0[v]
    base[24:36]=edge
    allowed={}
    for orig in by_trit:
        before=step(bytes(base),inverse(b.trit[orig]))
        choices=[]
        for n in range(81):
            x=step(before,b.trit[n])
            hit=canonical.get(bytes(x[i] for i in S[0]))
            if hit is None:continue
            sid,post=hit;pp,cc=inverses[post]
            e=bytes(cc[x[pp[i]]] for i in range(24,36))
            if (sid,e) not in prior_buckets:choices.append((n,sid,post,e))
        allowed[orig]=choices
    trit_index={p:i for i,p in enumerate(b.trit)}
    core_index={p:i for i,p in enumerate(b.core)}
    mapped_trits={}
    def conjugated_trit(post,n):
        k=post,n
        if k not in mapped_trits:
            p,_=inverses[post]
            mapped_trits[k]=trit_index[mul(inverse(p),mul(b.trit[n],p))]
        return mapped_trits[k]
    recipes={}; attempts=0; excluded=0; unnamed=0
    for key in selected:
        fi,ti,*cs=key; cost=prefixes[key]
        ts=report['reports'][fi-1]['selected_tuples'][ti]
        p=identity; price=0
        for j,(c,t) in enumerate(zip(cs,ts)):
            end=ends[j%2]
            p=mul(mul(p,end.core[c]),end.trit[t]);price+=end.depth[81*c+t]
        assert price==cost
        orig=original_trit[key]
        attempts+=81
        for n,sid,forward,e in allowed[orig]:
            x=step(frames[fi],mul(p,b.trit[n]))
            ppost,cpost=inverses[forward]
            x=transform(x,ppost,cpost)
            assert bytes(x[i] for i in S[0])==named[sid]
            assert x[24:36]==e
            nn=conjugated_trit(forward,n)
            P=visible[x[:24]]; q=action(enc(x,1),bp[P])
            k=(sid,e,q,P,nn)
            if k not in recipes or cost<recipes[k][0]: recipes[k]=(cost,key,n,forward)
    grouped=defaultdict(list)
    for (sid,e,q,P,n),(cost,key,orig,post) in recipes.items():grouped[sid,e,q].append((P,n,cost))
    # Bound shifted-mask construction before calling the native engine.
    hist=[[0]*12 for _ in range(81)]
    for n in range(81):
        for c in range(11520):hist[n][b.depth[81*c+n]]+=1
    # Bound the entire available prefix bank without expanding its cores.
    # Each priced final core contributes at most one state; collisions only
    # lower the union. This includes prefixes omitted by the pilot.
    all_upper={str(d):sum(sum(hist[n][:min(11,d-cost)+1])
                for key,cost in prefixes.items() if cost<=d
                for n,sid,post,e in allowed[original_trit[key]]) for d in (21,23)}
    shifts={(P,n,min(11,d-cost)) for rs in grouped.values() for P,n,cost in rs
            for d in (21,23) if cost<=d}
    work=sum(sum(hist[n][:lim+1]) for P,n,lim in shifts)
    assert work<=100_000_000, f'translation cap {work}'
    with tempfile.TemporaryDirectory(prefix='fto-six-trit-') as tmp:
        tmp=Path(tmp)
        with (tmp/'in').open('wb') as out:
            out.write(b''.join(bc));out.write(b.depth);out.write(struct.pack('<i',len(grouped)))
            for ix,((sid,e,q),rs) in enumerate(sorted(grouped.items())):
                out.write(struct.pack('<Iii',ix,len(rs),0))
                for P,n,cost in rs:out.write(struct.pack('<HBB',P,n,cost))
        exe=tmp/'union'
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_six_diagonal.cpp'),
                        '-o',str(exe)],check=True)
        proc=subprocess.run([str(exe),str(tmp/'in'),str(tmp/'out')],capture_output=True,
                            text=True,check=True,timeout=60)
        counts=[tuple(map(int,l.split())) for l in (tmp/'out').read_text().splitlines()]
    assert len(counts)==len(grouped)
    totals={str(d):sum(row[i] for row in counts) for i,d in enumerate((21,23),1)}
    per_edge=defaultdict(lambda:[0,0]); full=defaultdict(int)
    for (sid,e,q),(ix,c21,c23) in zip(sorted(grouped),counts):
        assert 0<=c21<=c23<=11520
        per_edge[sid,e][0]+=c21;per_edge[sid,e][1]+=c23
        if c23==11520:full[sid,e]+=1
    # Every selected recipe is reproducible from its original prefix and trit.
    # Dual replay a deterministic spread of affordable products.
    replay=0
    ordered=sorted(recipes.items())
    for (sid,e,q,P,n),(cost,key,orig,post) in ordered:
        last=next((c for c in range(11520) if cost+b.depth[81*c+n]<=23),None)
        if last is None:continue
        fi,ti,*cs=key; ts=report['reports'][fi-1]['selected_tuples'][ti];word=[]
        for j,(c,t) in enumerate(zip(cs,ts)):word+=ends[j%2].path(81*c+t)
        pp,cc=inverses[post]
        original_core=core_index[mul(pp,mul(b.core[last],inverse(pp)))]
        assert b.depth[81*original_core+orig]==b.depth[81*last+n]
        word+=b.path(81*original_core+orig)
        x=transform(play(frames[fi],word),pp,cc);g=visible[x[:24]]
        assert len(word)==cost+b.depth[81*last+n] and x[24:36]==e
        assert bytes(x[i] for i in S[0])==named[sid]
        assert action(enc(x,1),bp[g])==q
        check(x,rename(pp,undo(word)),23);replay+=1
        if replay==16:break
    # Save the complete price recipes and the exact bucket counts.
    pack=lambda q:sum(v<<(2*i) for i,v in enumerate(q))
    recipe_raw=''.join('\t'.join(map(str,(sid,e.hex(),pack(q),P,n,cost,orig,post,*key)))+'\n'
        for (sid,e,q,P,n),(cost,key,orig,post) in sorted(recipes.items())).encode()
    count_raw=''.join(f'{sid}\t{e.hex()}\t{pack(q)}\t{u}\t{v}\n'
        for (sid,e,q),(_,u,v) in zip(sorted(grouped),counts)).encode()
    stem='global-checker-six-trit'
    rp=D/(stem+'-recipes.tsv.gz');cp=D/(stem+'-counts.tsv.gz')
    rp.write_bytes(gzip.compress(recipe_raw,mtime=0));cp.write_bytes(gzip.compress(count_raw,mtime=0))
    result=dict(selected_prefixes=len(selected),available_prefixes=len(prefixes),
        selection='lowest 64 five-run prices plus cheapest prefix per original final trit',
        original_trits=len(by_trit),
        all_available_prefix_state_upper=all_upper,
        attempts=attempts,eligible_projection_attempts=sum(len(allowed[original_trit[k]]) for k in selected),
        possible_new_buckets=len({(sid,e) for choices in allowed.values() for n,sid,post,e in choices}),
        distinct_recipes=len(recipes),physical_edge_slice_buckets=len(per_edge),
        edge_q_buckets=len(grouped),states=totals,
        states_by_slice={str(s):[sum(v[i] for (sid,e),v in per_edge.items() if sid==s)
                               for i in range(2)] for s in range(24)},
        complete_diagonal_keys=sum(v==11520 for _,u,v in counts),
        edges_with_positive={str(d):sum(v[i]>0 for v in per_edge.values()) for i,d in enumerate((21,23))},
        translation_bound=work,native_log=proc.stderr.strip(),dual_replays=replay,
        recipes_file=rp.name,recipes_sha256=hashlib.sha256(recipe_raw).hexdigest(),
        counts_file=cp.name,counts_sha256=hashlib.sha256(count_raw).hexdigest(),
        seconds=round(monotonic()-start,3),scope='Named slices, new physical edge/slice buckets only; '
        'exact selected-prefix/trit/final-core language. Historical overlap unknown.')
    (D/(stem+'-transfer.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
