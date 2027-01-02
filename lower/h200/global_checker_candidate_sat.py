"""Exact bounded FTO reachability CNF and small encoding controls.

A timeout or an unchecked solver response is never an exclusion certificate.
"""
import argparse
import itertools
import json
import subprocess
import tempfile
import time
from pathlib import Path
from model import solved, moves, frames, identity, play, undo, require

# Each site's type is invariant under the face turns and free frames.
# Corners and centres use 3 bits, and the 12 distinguishable edges use 4.
SITES = [*range(24), *range(24,36), *range(36,60)]
WIDTH = [3]*24 + [4]*12 + [3]*24
OFFSET = [0]*24 + [24]*12 + [36]*24


def encode_value(j, x):
    v = x[j] - OFFSET[j]
    require(0 <= v < (1 << WIDTH[j]), 'site value')
    return v


class Formula:
    def __init__(self):
        self.n = 0
        self.clauses = []

    def var(self):
        self.n += 1
        return self.n

    def add(self, *lits):
        self.clauses.append(lits)

    def one(self, xs):
        self.add(*xs)
        for a,b in itertools.combinations(xs, 2):
            self.add(-a,-b)

    def dimacs(self, path):
        with path.open('w') as f:
            f.write(f'p cnf {self.n} {len(self.clauses)}\n')
            for c in self.clauses:
                f.write(' '.join(map(str,c)) + ' 0\n')


def build(target, depth):
    require(0 <= depth <= 23 and len(target)==60, 'depth or target')
    f = Formula()
    bits = [[ [f.var() for _ in range(WIDTH[j])] for j in SITES]
            for _ in range(depth+1)]
    choice = [[f.var() for _ in range(17)] for _ in range(depth)]
    goal = [f.var() for _ in frames]
    for t in range(depth):
        f.one(choice[t])
        # Padding is permitted only at the end. Identity has index 16.
        if t+1 < depth:
            f.add(-choice[t][16], choice[t+1][16])
        for m,perm in enumerate((*moves, identity)):
            selected = choice[t][m]
            for j in SITES:
                k = perm[j]
                require(WIDTH[k]==WIDTH[j] and OFFSET[k]==OFFSET[j], 'site type')
                for a,b in zip(bits[t+1][j],bits[t][k]):
                    f.add(-selected,-a,b)
                    f.add(-selected,a,-b)
    for j in SITES:
        v = encode_value(j,target)
        for b,z in enumerate(bits[0][j]):
            f.add(z if v >> b & 1 else -z)
    f.one(goal)
    for i,frame in enumerate(frames):
        for j in SITES:
            v = encode_value(j,frame)
            for b,z in enumerate(bits[depth][j]):
                f.add(-goal[i], z if v >> b & 1 else -z)
    return f,bits,choice,goal


def assignment(target, path, depth, parts):
    f,bits,choice,goal = parts
    require(len(path)<=depth, 'path length')
    values = {}
    state = target
    for t in range(depth+1):
        for j in SITES:
            v = encode_value(j,state)
            for b,z in enumerate(bits[t][j]):
                values[z] = bool(v >> b & 1)
        if t<depth:
            m = path[t] if t<len(path) else 16
            for i,z in enumerate(choice[t]):
                values[z] = i==m
            if m<16:
                state=play(state,[m])
    require(state in frames, 'path does not reach a solved frame')
    for i,z in enumerate(goal):
        values[z] = frames[i]==state
    require(len(values)==f.n, 'assignment size')
    require(all(any(values[abs(z)] == (z>0) for z in c) for c in f.clauses),
            'unsatisfied clause')
    return True


def controls():
    # Test all one-turn inputs and all frames, including identity padding.
    n=0
    for frame in frames:
        for m in range(16):
            target=play(frame,[m])
            parts=build(target,2)
            assignment(target,[m^8],2,parts)
            n+=1
    # Exhaustively compare zero-depth feasibility with the solved-frame set.
    for target in [*frames,play(solved,[0])]:
        f,bits,choice,goal=build(target,0)
        for i in range(len(frames)):
            # A satisfying assignment must select exactly one of these frames.
            vals={z: j==i for j,z in enumerate(goal)}
            for j in SITES:
                v=encode_value(j,target)
                vals.update({z:bool(v>>b&1) for b,z in enumerate(bits[0][j])})
            sat=all(any(vals[abs(z)]==(z>0) for z in c) for c in f.clauses)
            require(sat==(target==frames[i]), 'zero-depth control')
    return n


def decode_model(output, f, choice):
    literals = [int(v) for line in output.splitlines() if line.startswith('v ')
                for v in line.split()[1:] if v != '0']
    values = {abs(v): v > 0 for v in literals}
    require(len(values)==f.n and all(any(values[abs(v)] == (v>0) for v in c)
                                     for c in f.clauses), 'invalid SAT assignment')
    selected = [next(i for i,v in enumerate(row) if values[v]) for row in choice]
    path = [m for m in selected if m<16]
    require(selected == path + [16]*(len(selected)-len(path)), 'invalid padding')
    return path


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--scramble',default='57a4ad96d67ca73d628b6da0')
    p.add_argument('--depth',type=int,default=23)
    p.add_argument('--solve-seconds',type=int,default=0)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    require(a.solve_seconds in range(0,31), 'bounded solver time 0..30 s')
    path=[int(c,16) for c in a.scramble]
    target=play(solved,path)
    n=controls()
    f,bits,choice,goal=build(target,a.depth)
    result={'scramble':a.scramble,'depth':a.depth,'variables':f.n,
            'clauses':len(f.clauses),'positive_controls':n}
    if len(path)<=a.depth:
        assignment(target,undo(path),a.depth,(f,bits,choice,goal))
        result['known_path_replayed']=True
    from single_target import check_solution, variants
    result['orientations'] = len(variants(target))
    with tempfile.TemporaryDirectory() as td:
        case=Path(td)/'case.tsv'
        case.write_text('candidate\t'+target.hex()+'\t'+a.scramble+'\n')
        # Even when the proposed construction exceeds the requested depth,
        # independently replay its inverse on both physical models.
        check_solution(case,undo(path),len(path))
        result['construction_replayed']=True
        cnf=Path(td)/'case.cnf'
        f.dimacs(cnf)
        if a.output:
            require(not a.output.exists(), 'output already exists')
            a.output.write_bytes(cnf.read_bytes())
        if a.solve_seconds:
            t=time.monotonic()
            try:
                r=subprocess.run(['z3','-dimacs',f'-T:{a.solve_seconds}',
                                  '-memory:1024',str(cnf)],capture_output=True,text=True,
                                 timeout=a.solve_seconds+5)
                result['solver_output']=r.stdout.splitlines()[:1]
                result['solver_stderr']=r.stderr[:300]
                result['exit_code']=r.returncode
                if r.stdout.startswith('s SATISFIABLE'):
                    answer=decode_model(r.stdout,f,choice)
                    check_solution(case,answer,a.depth)
                    result['verified_solution']=''.join(format(m,'x') for m in answer)
            except subprocess.TimeoutExpired:
                result['solver_output']=['process timeout']
            result['seconds']=round(time.monotonic()-t,3)
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
