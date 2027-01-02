"""Count and benchmark safe local rewrites in the standard face-turn grammar."""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from model import identity, moves, allow, group_actions, step, play, undo, require

HERE = Path(__file__).resolve().parent
BASE = tuple(int(c, 16) for c in '0189018')
SHORT = tuple(int(c, 16) for c in '10981')


def rules():
    out = {}
    for p, _ in group_actions():
        q = bytes(p.index(i) for i in identity)
        conjugate = [moves.index(step(q, step(m, p))) for m in moves]
        for a, b in ((BASE, SHORT), (undo(BASE), undo(SHORT))):
            x, y = (tuple(conjugate[i] for i in w) for w in (a, b))
            require(play(identity, x) == play(identity, y), 'rewrite identity')
            require(all(allow[16*i+j] for i,j in zip(x,x[1:])), 'non-normal pattern')
            require(x not in out or out[x] == y, 'conflicting rewrite')
            out[x] = y
    return out


def count(max_depth, patterns):
    # Store only the longest suffix that is a proper prefix of a pattern.
    prefixes = {()}
    for p in patterns:
        prefixes.update(p[:i] for i in range(1, len(p)))
    transition = {}
    for p in prefixes:
        for m in range(16):
            q = p + (m,)
            if any(q[-len(x):] == x for x in patterns):
                transition[p,m] = None
            else:
                transition[p,m] = max((x for x in prefixes if not x or q[-len(x):] == x), key=len)
    states = {((), -1): 1}
    result = [1]
    for _ in range(max_depth):
        nxt = {}
        for (p,last), n in states.items():
            for m in range(16):
                if last >= 0 and not allow[16*last+m]:
                    continue
                q = transition[p,m]
                if q is None:
                    continue
                key = q,m
                nxt[key] = nxt.get(key,0) + n
        states = nxt
        result.append(sum(states.values()))
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bench', action='store_true')
    ap.add_argument('--depth', type=int, default=7)
    args = ap.parse_args()
    require(1 <= args.depth <= 7, 'benchmark depth must be 1..7')
    r = rules()
    a, b = count(23, {}), count(23, r)
    result = {'rules':len(r), 'normal':a, 'rewritten':b}
    if args.bench:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d/'moves').write_bytes(b''.join(moves) + allow)
            (d/'patterns').write_text(''.join(''.join(format(m,'x') for m in p)+'\n' for p in sorted(r)))
            subprocess.run(['c++','-O3','-std=c++17',str(HERE/'global_checker_move_pruning.cpp'),'-o',str(d/'bench')],check=True)
            result['benchmark'] = json.loads(subprocess.check_output(
                [str(d/'bench'),str(d/'moves'),str(d/'patterns'),str(args.depth)],text=True))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
