"""Check the overlap calculation, including the opposite physical actions."""
from argparse import ArgumentParser
from ast import literal_eval
from collections import Counter
import json
import os
from pathlib import Path
from random import Random
import re
from subprocess import run
from tempfile import TemporaryDirectory

from global_checker_cells import ROOT, recover
from global_checker_cross import A, B, FACTORS, G, audit, generated, inverse, times
from model import group_actions, identity, moves, require, rotations, solved, step

REPORT = ROOT/'global-checker-cross.txt'


def sites(faces):
    return tuple(36+3*f+k for f in faces for k in range(3))


def core(faces, opposite):
    support = set(range(24)) | set(sites(opposite))
    gens = [bytes(moves[f][i] if i in support else i for i in identity) for f in faces]
    group = generated(gens)
    lookup = {g[:24]:g for g in group}
    require(len(group)==len(lookup)==len({step(solved,g)[:24] for g in group})==G,
            'corner factor')
    return lookup, gens


def actions():
    V, vg = core(A,B)
    T, tg = core(B,A)
    require(V.keys()==T.keys(),'common group')
    # Generate the frame action on sites explicitly. Conjugation preserves
    # the two core groups, and the swap exchanges them.
    swap = audit()['swap']
    site, = [p for p,c in group_actions() if step(c,step(solved,p))==solved
             and all(step(m,p)==step(p,moves[j]) for m,j in zip(moves,swap))]
    for p in [*rotations,site]:
        for gs, target in [(vg,T if p==site else V),(tg,V if p==site else T)]:
            for m in gs:
                z = step(inverse(p),step(m,p))
                require(target[z[:24]]==z,'core conjugation')

    # Use balanced colours with repeated lifts. Draw all corner actions,
    # and recover both normalized keys on 60 physical sites.
    rng = Random(1646)
    base = bytearray(solved)
    for faces, action in [(A,T),(B,V)]:
        slots = sites(faces)
        vals = [base[i] for i in slots]
        for _ in range(100):
            rng.shuffle(vals)
            for i,x in zip(slots,vals):
                base[i] = x
            if sum(step(base,p)[36:]==base[36:] for p in action.values())>1:
                break
        else:
            raise ValueError('no nonfree centre orbit')
    base = bytes(base)
    corners = list(T)
    for y in corners:
        i,j = rng.choices(corners,k=2)
        # Set s=i, t=j*y. Undoing y on each side must give
        # (i*y^-1, j*y) for B and (i,j) for A.
        def centres(s,t):
            return step(step(base,T[s]),V[t])[24:]
        state = step(solved,y)+centres(i,times(j,y))
        require(step(state,inverse(T[y]))==base[:24]+centres(times(i,inverse(y)),times(j,y)),
                'B normalized key')
        require(step(state,inverse(V[y]))==base[:24]+centres(i,j),'A normalized key')

    # Test a centred eigenfunction using the actual six pairs of sites
    # on the B side. Only 36 possible combinations of the two preimages
    # of pair zero occur, so this checks all G^2 rows of the operator.
    pairs = (0,1,2,3,4,2,3,1,5,0,4,5)
    slots = sites(B)
    counts = Counter()
    for v in V.values():
        p = [pairs[slots.index(v[i])] for i in slots]
        perm = [p[pairs.index(k)] for k in range(6)]
        require(sorted(perm)==list(range(6)) and p==[perm[k] for k in pairs],'pair action')
        counts[perm[0],perm.index(0)] += 1
    def c(x,y):
        return 6*int(x==y)-1
    require(all(sum(n*c(x,i) for (x,y),n in counts.items())==0 for i in range(6)),
            'uncentred coefficient')
    for i in range(6):
        for j in range(6):
            image = sum(n*c(x,i)*c(y,j) for (x,y),n in counts.items())
            require(5*image==G*c(i,0)*c(j,0),'eigenvalue witness')
    print('checked both normalizations, conjugations, and exact 1/5 witness',flush=True)


def evidence(tmp):
    report = audit()
    require(report==json.loads((ROOT/'global-checker-cross.json').read_text()),'recorded result')
    require(recover(ROOT/'global-checker-eight.txt')==
            json.loads((ROOT/'global-checker-eight.json').read_text()),'previous count')
    source = (ROOT.parents[2]/'lean/Fto/Lower/GlobalCheckerCross.lean').read_text()
    mat = literal_eval(source.split('def mat : List (List Int) := ')[1].split('def g : Int')[0])
    degrees = literal_eval(source.split('def degrees : List Int := ')[1].splitlines()[0])
    raw = REPORT.read_text()
    rows = [list(map(int,l.split()[1:])) for l in raw.splitlines() if l.startswith('matrix ')]
    require(rows==mat and tuple(degrees)==FACTORS and f'def g : Int := {G}\n' in source,
            'Lean input differs')
    cert = source.split('def netLines : List Line := [')[1].split(']')[0]
    net = [list(map(int,v.split(','))) for v in re.findall('⟨([0-9,]+)⟩',cert)]
    cells = json.loads((ROOT/'global-checker-eight.json').read_text())['levels']
    require(net==[[r['middles'],r['new_keys'],s['cutoff'],s['deficit_per_middle']]
                  for r,s in zip(cells,report['levels'])], 'Lean prices differ')
    require(f"    {report['positions_at_least']} ≤ both := by" in source, 'Lean total differs')
    for mutated,why in [(raw.replace('matrix 264960','matrix 264961',1),'class convolution'),
                        (raw.replace('moment 8 177038067','moment 8 177038066'),'moment mismatch'),
                        (raw.split('groups ')[0],'different run')]:
        wrong = tmp/'wrong'
        wrong.write_text(mutated)
        try:
            audit(wrong)
        except ValueError as e:
            require(str(e)==why,'different rejection')
        else:
            raise ValueError('mutated evidence accepted')
    print('matched reports and Lean inputs, rejected three corrupt reports',flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--full',action='store_true',help='repeat both eight-turn enumerations')
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        d = Path(temp)
        actions()
        evidence(d)
        exe = d/'cross'
        run([os.environ.get('CXX','c++'),'-std=c++17','-O3','-march=native','-pthread',
             str(ROOT.parent/'global_checker_cross.cpp'),'-o',str(exe)],check=True)
        for opts in ([['8'],['8','--audit']] if args.full else [['0','--audit']]):
            result = run([str(exe),*opts], input=solved+b''.join(moves+rotations),
                         check=True,capture_output=True)
            ref = REPORT.read_bytes()
            if opts[0]=='0':
                ref = ref.split(b'moment ')[0]
            require(result.stdout==ref,'native mismatch')
            if '--audit' in opts:
                require(b'direct scores 239500800 transporters 1683990\n' in result.stderr,
                        'direct control missing')
            print('matched native report',*opts,flush=True)


if __name__=='__main__':
    main()
