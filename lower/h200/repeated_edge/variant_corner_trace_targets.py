"""Measure the full corner-only orbit ceiling of short body routes."""
import argparse, gzip, hashlib, json, struct, subprocess, sys, tempfile, time, operator
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
START=time.perf_counter()
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from model import allow, corner_tree, frames, group_actions, identity, moves, play, rotations, solved, step, undo
from extend23 import check, inverse
from inverse_six_test import conjugate
from global_checker_index_trace_next import reduce_prefix

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

@lru_cache(None)
def backturns(perm):
    turns=conjugate(perm)
    return tuple(turns.index(m) for m in range(16))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('factors','indexed','body','loops','output'):p.add_argument(name,type=Path)
    p.add_argument('--variants',type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    corners=sorted(corner_tree())
    gaps=[bytes.fromhex(s.split()[0]) for s in (ROOT/'results/global-return-gaps.tsv').read_text().splitlines()]
    with gzip.open(a.indexed,'rt') as f:
        targets=[(f'index:{r}:{c}',corners[int(c)]+gaps[int(r)])
                 for r,c in (line.split() for line in f)]
    targets += [(f'body6576:{i}',bytes.fromhex(x)) for i,x in
                (line.split() for line in a.body.read_text().splitlines())]
    raw=a.factors.read_bytes();off=576*120
    nk=struct.unpack_from('<I',raw,off)[0];off+=4
    original=[raw[off+24*i:off+24*(i+1)] for i in range(nk)];off+=24*nk
    nb=struct.unpack_from('<I',raw,off)[0];off+=4
    if (nk,nb)!=(225,485857) or len(raw)!=off+60*nb:raise ValueError('factor layout')
    def body(i):return raw[off+60*i:off+60*i+36]
    atoms=[tuple(int(c,16) for c in s) for s in
           (ROOT.parents[1]/'upper/construct23/corner-loops/loops.tsv').read_text().splitlines()]
    bank={}
    for w in [()]+atoms+[a+b for a in atoms for b in atoms]+[
            tuple(int(c,16) for c in s) for s in a.loops.read_text().splitlines()]:
        x=play(solved,w)
        if len(w)>23 or x[24:]!=solved[24:]:raise ValueError('invalid bank')
        c=x[:24]
        if c not in bank or (len(w),w)<(len(bank[c]),bank[c]):bank[c]=w
    if list(bank)[:225]!=original:raise ValueError('bank ordering')
    expanded=raw[:576*120]+struct.pack('<I',len(bank))+b''.join(bank)+struct.pack('<I',nb)+raw[off:]
    real_count=len(targets)
    group=group_actions()
    for i in range(16):
        w=tuple((i+j)%16 for j in range(i%6))
        k=list(bank.values())[(i*37)%len(bank)]
        w=w[:23-len(k)]
        x=play(solved,k+w)
        targets.append((f'control:{i}',x))
        p,c=group[(31*i+1)%len(group)]
        targets.append((f'control-transformed:{i}',step(inverse(c),step(x,inverse(p)))))
    prep=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'symbolic_region_probe.cpp'),
                        '-o',str(d/'probe')],check=True)
        (d/'factors').write_bytes(expanded)
        (d/'targets').write_bytes(b''.join(x for _,x in targets))
        subprocess.run([d/'probe',d/'factors',d/'targets',d/'out',d/'matches'],
                       check=True,capture_output=True)
        triples=list(struct.iter_unpack('<III',(d/'matches').read_bytes()))
    projected=time.perf_counter()
    wanted={body(b) for _,_,b in triples}
    routes=defaultdict(list)
    def visit(perm,w):
        b=bytes(solved[i] for i in perm[24:])
        if b in wanted:routes[b].append((w,perm[:24]))
        if len(w)==5:return
        for m in range(16):
            if not w or allow[16*w[-1]+m]:visit(step(perm,moves[m]),w+(m,))
    visit(identity,())
    enumerated=time.perf_counter()
    hits={};route_tests=0; needed=defaultdict(dict)
    possible=set(); possible_keys=set(); finite_tests=0; budget_possible=set(); best_cost={}; min_loop={}
    corner_orbit=set(corners)
    for t,g,b in triples:
        name,x=targets[t];perm,colour=group[g]
        y=step(colour,step(x,perm))
        if y[24:]!=body(b):raise ValueError('body transporter')
        for w,wp in routes[body(b)]:
            route_tests+=1
            # y = solved * k * w, so undo the corner-site permutation of w.
            c=bytearray(24)
            for i,j in enumerate(wp):c[j]=y[i]
            ck=bytes(c)
            if not name.startswith('control') and ck in corner_orbit:
                needed[ck][(name,g,w)]=(x,perm)

                possible.add(name);possible_keys.add(ck);finite_tests+=1
                # An optimistic lower bound of zero cost for a missing loop.
                if len(w)<=23:budget_possible.add(name)
            k=bank.get(ck)
            if not name.startswith('control') and k is not None:
                cost=len(k)+len(w)
                best_cost[name]=min(best_cost.get(name,999),cost)
                min_loop[ck]=min(min_loop.get(ck,999),len(k))
            if k is None:continue
            reduced=reduce_prefix(k+w)
            if len(reduced)>23:continue
            turn=conjugate(perm);backturn=[turn.index(m) for m in range(16)]
            answer=tuple(backturn[m] for m in undo(reduced))
            check(x,answer)
            if name not in hits or len(answer)<len(hits[name]):hits[name]=answer
    # Keep alternate physical witnesses by their last three turns. The
    # colour state alone is insufficient for trace reduction at a boundary.
    variants={}
    normalized=[]
    for p,c in group:
        r=rotations[frames.index(step(c,step(solved,p)))]
        q=step(p,inverse(r))
        if step(c,step(solved,q))!=solved:raise ValueError('normalization')
        normalized.append((q,c,conjugate(q)))
    for line in a.variants.read_text().splitlines():
        w=tuple(int(c,16) for c in line)
        x=play(solved,w)
        if len(w)>14 or x[24:]!=solved[24:]:raise ValueError('variant')
        check(x,undo(w),14)
        for q,c,r in normalized:
            y=step(c,step(x,q))[:24]
            v=tuple(r[m] for m in w)
            key=(y,v[-3:])
            if key not in variants or (len(v),v)<(len(variants[key]),variants[key]):
                variants[key]=v
    variant_setup=time.perf_counter()
    pair_tests=pair_matches=reduction_tests=0
    # Invert the second corner permutation to look up the first loop in
    # the existing bank. This avoids a Cartesian scan of both banks.
    for (c2,_),k2 in variants.items():
        p2=play(identity,k2)[:24]
        inv=bytes(p2.index(j) for j in range(24))
        apply=operator.itemgetter(*inv)
        for ck,contexts in needed.items():
            c1=bytes(apply(ck));pair_tests+=1
            k1=bank.get(c1)
            if k1 is None or len(k1)+len(k2)>28:continue
            pair_matches+=1
            for (name,g,w),(x,perm) in contexts.items():
                reduction_tests+=1
                reduced=reduce_prefix(k1+k2+w)
                if len(reduced)>23:continue
                backturn=backturns(perm)
                answer=tuple(backturn[m] for m in undo(reduced))
                if name not in hits or (len(answer),answer)<(len(hits[name]),hits[name]):
                    check(x,answer)
                    hits[name]=answer
    controls=[name for name,_ in targets[real_count:]]
    if any(name not in hits for name in controls):raise ValueError('positive control missing')
    hits={name:w for name,w in hits.items() if not name.startswith('control')}
    real_triples=[(t,g,b) for t,g,b in triples if t<real_count]
    report=dict(scope='Trace-reduced corner loops with alternate three-turn endings, followed by normalized body routes through depth 5. No global coverage inference.',
                input_sha256={str(p):digest(f) for p,f in [('factors',a.factors),('indexed',a.indexed),
                             ('body',a.body),('loops',a.loops),('gap_index',ROOT/'results/global-return-gaps.tsv')]},
                targets=real_count,positive_controls=len(controls),
                body_projection_targets=len({t for t,_,_ in real_triples}),
                body_transporters=len(real_triples),distinct_matching_bodies=len({body(b) for _,_,b in real_triples}),
                matching_body_routes_including_controls=sum(map(len,routes.values())),corner_tests_including_controls=route_tests,
                bank_size=len(bank),dual_verified_new=len(hits),
                variant_count=len(variants),variant_sha256=digest(a.variants),
                paired_loop_tests=pair_tests,paired_loop_matches=pair_matches,trace_reduction_tests=reduction_tests,
                full_corner_orbit_optimistic_targets=len(possible),
                distinct_required_corner_states=len(possible_keys),
                full_corner_orbit_optimistic_route_tests=finite_tests,
                targets_with_known_loop_cost=len(best_cost),
                best_known_total_cost_histogram=dict(sorted(Counter(best_cost.values()).items())),
                required_corner_known_cost_histogram=dict(sorted(Counter(min_loop.values()).items())),
                targets_without_known_loop_cost=len(possible)-len(best_cost),
                seconds=dict(prepare=prep-START,projection=projected-prep,
                             routes=enumerated-projected,variant_setup=variant_setup-enumerated,verify=time.perf_counter()-variant_setup,
                             total=time.perf_counter()-START),
                witnesses={n:''.join(f'{m:x}' for m in w) for n,w in hits.items()})
    with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
