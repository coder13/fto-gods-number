"""Reproduce the paired-entry certificates, with optional full native re-enumeration."""
from argparse import ArgumentParser
from collections import Counter
from itertools import permutations
import json
import os
from pathlib import Path
from random import Random
from subprocess import run
from tempfile import TemporaryDirectory

from global_checker_arrivals import (A, ARRIVALS, BALL, CORNERS, N, PROFILE, ROOT,
                                     analyze, bundles, credits, dual, histogram, profile, verify)
from global_checker_cross import inverse
from global_checker_route import B_SITES, EDGES, Route
from model import identity, moves, play, require, rotations, solved, step

MODEL = solved+b''.join(moves+rotations)
SUMMARY = ROOT/'global-checker-arrivals.json'


def physical():
    """Synthesize two actual entries into the same block, with independent
    left trits and frames. Check the normalized key, displacement and a
    common endpoint by replaying both 60-site constructions."""
    rng = Random(31081)
    route = Route()
    a,b = route.left,route.right
    def mul(*seq):
        x = identity
        for y in seq:
            x = step(x,y)
        return x
    def aligned(m):
        # Independent minimization over all 81 x 972 alignments.
        best = None
        for t,r,_,back in route.frames:
            q = mul(m,back)
            e = q[EDGES]
            for s in a.trit:
                value = step(s,e)
                if best is None or value<best:
                    best,entry,unique = value,(q,b.trit[t],r),True
                elif value==best:
                    unique = False
        return entry if unique else None
    def anchored(entry,c):
        m,t,r = entry
        p = mul(c,m)
        core = b.core[b.corner[p[:24]]]
        return mul(solved,p,inverse(core)),mul(core,t),r
    def trit(q):
        return next(x for x in b.trit if x[EDGES]==q[EDGES])
    def cost(q):
        i,j = b.corner[q[:24]],b.trit.index(trit(q))
        require(mul(b.core[i],b.trit[j])==q,'not a finishing action')
        return b.depth[i*81+j]
    group = [p for p in a.core if all(len({solved[p[i+j]] for j in range(3)})==1
             for i in B_SITES[::3])]
    require(len(group)==12,'lift size')
    checks = 0
    for r in rotations:
        while True:
            m = play(identity,rng.choices(range(16),k=8))
            one = aligned(m)
            if one:
                break
        da,dc = rng.choice(a.trit),rng.choice(a.core)
        right = mul(rng.choice(b.core),rng.choice(b.trit))
        other = mul(da,dc,m,right,r)
        two = aligned(other)
        require(two is not None,'other edge alignment')
        z = rng.choice(a.core)
        relative = mul(one[2],right,inverse(one[2]))
        require(cost(relative)==cost(right),'length after conjugation')
        for gamma in group:
            c = mul(gamma,z)
            d = mul(c,inverse(dc))
            row,x,rx = anchored(one,c)
            alt,y,ry = anchored(two,d)
            require(row[:24]==solved[:24] and row[36:]==alt[36:] and
                    mul(inverse(x),y)==relative,'key or displacement')
            finish = mul(rng.choice(b.core),rng.choice(b.trit))
            for t in a.trit:
                other_t = mul(t,inverse(da))
                u = mul(solved,t,c,m,inverse(rx),finish)
                v = mul(solved,other_t,d,other,inverse(ry),inverse(relative),finish)
                require(u==v,'common endpoint mismatch')
                require(mul(solved,t,c,m,inverse(rx),inverse(x))[36:]==row[36:],
                        'inconsistent block coordinates')
                checks+=1
    print('physical checks',checks,flush=True)


def prices():
    rng = Random(16471)
    for _ in range(80):
        items = [(0, rng.randrange(12),rng.randrange(12),rng.randrange(12)) for _ in range(6)]
        roles = rng.choices(range(4),k=len(items))
        counts = [roles.count(i) for i in range(4)]
        rows = Counter(items)
        optimum = min(sum(x[i] for x,i in zip(items,assignment))
                      for assignment in set(permutations(roles)))
        require(verify(rows,counts,dual(rows,counts))[1]==optimum,'tiny optimum')
    print('80 toy transport problems matched exhaustive search',flush=True)


def rejects(fn):
    try:
        fn()
    except ValueError:
        return
    raise ValueError('mutation accepted')


def evidence(tmp):
    data = ARRIVALS.read_text()
    bad = tmp/'bad'
    for s in [data.rsplit('groups',1)[0],data.replace('arrival 2 48','arrival 2 49'),
              data.replace('78848352 190368','78848353 190367')]:
        bad.write_text(s)
        rejects(lambda: analyze(bad))
    bad.write_text(PROFILE.read_text().replace('cap 1 0 0 1','cap 1 0 0 2'))
    rejects(lambda: profile(bad))
    caps = profile()
    require(caps[1,8][8]==667507 and caps[4,8][8]==640842,'reference overlaps')
    rates = credits(caps,True)
    for k in range(1,12):
        for i in range(12):
            for j in range(12):
                require(rates[k][i]+rates[k][j]<=max(0,10*(BALL[i]+BALL[j]-caps[k,i][j])-N),
                        'mixed pair bound')
    report = json.loads(SUMMARY.read_text())
    require(report==analyze(),'different optimized certificate')
    # Verify all chosen prices directly, without solving an assignment.
    profiles = bundles(histogram(A))
    net = full = 0
    require(len(profiles)==report['distinct_bundle_profiles']==43,'bundle distribution')
    for r in report['levels']:
        d = r['depth']
        best = 0
        for mode in ('single','selective'):
            rec = r[mode]
            price = rec['prices']
            need = [r['normalized_middles'] if mode=='single' else r['arrivals'],
                    r['keys'] if mode=='single' else r['single_keys']]
            need = [need[0]*CORNERS,need[1]]+([0]*11 if mode=='single' else
                                                    [2*x for x in r['pairs_by_distance']])
            need[0]-=sum(need[1:])
            require([12*n for n in rec['demand']]==need and len(price)==len(need)
                    and min(price)==price[0]==0,'price demand')
            loss = 0
            for h,n in profiles.items():
                weight = [0]+[sum(h[i]*row[min(11,23-i-d)] for i in range(12))
                               for row in rates]
                loss+=n*max(p-w for p,w in zip(price,weight))
            loss*=r['normalized_middles'] if mode=='single' else r['arrivals']
            paid = sum(p*n for p,n in zip(price,need))//12-loss
            require(loss==rec['loss'] and paid==rec['guarantee'],'price replay')
            best = max(best,paid)
        net+=best
        # For full blocks take exactly the cheapest k/12 groups, with
        # multiplicity, without using any dual variables.
        remaining = r['keys']//12
        direct = 0
        for available,n in sorted((sum(h[:13-d]),n) for h,n in profiles.items()):
            take = min(remaining,n*r['normalized_middles'])
            remaining-=take
            direct+=available*take
        require(not remaining and direct==r['blocks']['guarantee'],'full-block cutoff')
        full+=direct
    require(net==report['net'] and full==report['full_blocks_at_least'],'wrong total')
    print('checked certificate and rejected four mutations',flush=True)


def lean_table(report,blocks=False):
    levels = report['levels']
    winners = [r['blocks'] if blocks else max((r['single'],r['selective']),
               key=lambda v:v['guarantee']) for r in levels]
    entries = ',\n'.join('  ⟨'+','.join(json.dumps(v[k],separators=(',',':'))
                                      for k in ('demand','prices','loss'))+'⟩' for v in winners)
    return ('def whole' if blocks else 'def tiers')+' : List Tier := [\n'+entries+']'


def lean():
    report = json.loads(SUMMARY.read_text())
    src = (ROOT.parents[2]/'lean/Fto/Lower/GlobalCheckerArrivals.lean').read_text()
    require(lean_table(report) in src and lean_table(report,True) in src and
            f"total whole bound = {report['full_blocks_at_least']} := by decide +kernel" in src and
            f"total tiers bound = {report['net']} := by decide +kernel" in src and
            f"    {report['positions_at_least']} ≤ both := by" in src,'Lean inputs differ')
    print('matched Lean prices, losses and totals',flush=True)


def native(tmp,full=False,direct=False):
    def build(name):
        exe = tmp/name
        run([os.environ.get('CXX','c++'),'-std=c++17','-O3','-march=native',
             str(ROOT.parent/f'global_checker_{name}.cpp'),'-o',str(exe)],check=True)
        return str(exe)
    def compare(args,ref):
        proc = run(args,input=MODEL,stdout=-1,check=True)
        require(proc.stdout==ref.read_bytes(),f'native mismatch {ref}')
        print('reproduced',ref.name,*args[1:],flush=True)
    compare([build('cells'),'4','--fast','--all-checks'],ROOT/'global-checker-four.txt')
    if full:
        compare([build('profile')],PROFILE)
    exe = build('arrivals')
    for d in ([4,7,8] if full else [4]):
        ref = ARRIVALS if d==8 else ROOT/f'global-checker-arrivals{d}.txt'
        compare([exe,str(d)],ref)
        if direct or d==4:
            compare([exe,str(d),'--audit'],ref)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--full',action='store_true',help='also regenerate all overlaps and depths 7, 8')
    p.add_argument('--direct',action='store_true',help='also run the unrestricted DFS at each depth')
    args = p.parse_args()
    with TemporaryDirectory() as tmp:
        prices()
        physical()
        evidence(Path(tmp))
        lean()
        native(Path(tmp),args.full,args.direct)


if __name__=='__main__':
    main()
