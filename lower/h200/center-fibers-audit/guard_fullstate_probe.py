"""Bounded full-state witness search near control A. Timeouts are unknown."""
import argparse
import json
from pathlib import Path
import random
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(ROOT / 'upper'))
from model import play, solved, frames
from guard_cover_routes import tables
from guard_cover_smt import S
import convert
import stickers32


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--solver', required=True)
    ap.add_argument('--tables', required=True)
    ap.add_argument('--count', type=int, default=24)
    ap.add_argument('--ms', type=int, default=2000)
    ap.add_argument('--threads', type=int, default=4)
    ap.add_argument('--other-orbit', action='store_true')
    ap.add_argument('--bounds', action='store_true')
    ap.add_argument('--guided', action='store_true')
    args = ap.parse_args()
    _, ix, selected, _ = tables(json.loads((HERE/'guard-cover-local12.json').read_text()))
    def hit(x):
        for side in range(2):
            part = tuple(sorted(tuple(sorted(i for i in S[side] if x[i] == c))
                                for c in {x[i] for i in S[side]}))
            if ix[side][part] in selected[side]:
                return True
        return False
    a = bytes.fromhex((HERE.parent/'results/single-target/A.tsv').read_text().split()[1])
    scramble = [int(c, 16) for c in json.loads(
        (HERE.parent/'results/single-target/A23.json').read_text())['result']['scramble']]
    geo = {convert.move(name): p for name, p in stickers32.moves().items()}
    assert len(geo) == 16
    def physical(raw, word):
        for m in word:
            raw = bytes(raw[i] for i in geo[m])
        return raw
    raw_a = physical(stickers32.SOLVED, scramble)
    assert convert.project(raw_a) == a and play(solved, scramble) == a
    seen = set()
    candidates = []
    for m in range(16):
        for n in range(16):
            state = play(a, [m, n])
            if state in seen or not hit(state):
                continue
            seen.add(state)
            raw = physical(raw_a, [m, n])
            assert convert.project(raw) == state
            candidates.append(([m, n], state, raw))
    assert len(candidates) == 96
    random.Random(22312).shuffle(candidates)
    if args.other_orbit:
        from model import group_actions, step
        stabilizer=[(p,c) for p,c in group_actions() if step(c,step(a,p))==a]
        anchor=candidates[1][1]
        orbit={step(c,step(anchor,p)) for p,c in stabilizer}
        candidates=[r for r in candidates if r[1] in orbit and r[1]!=anchor]
        assert len(candidates)==47
    assert 1 <= args.count <= len(candidates)
    start = time.monotonic()
    p = subprocess.Popen([args.solver, args.tables, str(args.threads), str(args.ms)],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    ready = p.stdout.readline().strip()
    if ready != 'ready':
        raise RuntimeError('solver failed to initialize: ' + ready)
    setup = time.monotonic() - start
    def query(state, raw, known=0):
        digits = ''.join(map(str, raw))
        t = time.monotonic()
        p.stdin.write(digits + ('\t' + str(known) if args.guided else '') + '\n')
        p.stdin.flush()
        line = p.stdout.readline().rstrip('\n')
        elapsed = time.monotonic() - t
        if not line.startswith(digits + '\t'):
            raise RuntimeError('unexpected solver output: ' + line)
        fields = line.split('\t')
        assert len(fields) == (4 if args.bounds or args.guided else 2)
        word = [convert.move(m) for m in fields[1].split()]
        lower, nodes = (map(int, fields[2:]) if args.bounds or args.guided else (None, None))
        if word:
            assert len(word) <= 21 and play(state, word) in frames
            assert convert.project(physical(raw, word)) == play(state, word)
        return word, elapsed, lower, nodes
    for m in range(16):
        control = play(solved, [m])
        word, _, _, _ = query(control, physical(stickers32.SOLVED, [m]))
        assert word and len(word) == 1, ('one-turn control failed', m)
    rows = []
    for prefix, state, raw in candidates[:args.count]:
        word, elapsed, lower, nodes = query(state, raw, 21 if args.guided else 0)
        rows.append(dict(prefix=prefix, state=state.hex(), solution=word or None,
                         proven_lower_bound=lower, nodes=nodes, seconds=round(elapsed, 3)))
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError('solver exited unsuccessfully')
    print(json.dumps(dict(seed=22312, other_orbit=args.other_orbit, guided=args.guided, candidates=len(candidates), tested=len(rows),
                          found=sum(r['solution'] is not None for r in rows),
                          ms=args.ms, threads=args.threads, one_turn_controls=16, setup_seconds=round(setup, 3),
                          total_seconds=round(time.monotonic()-start, 3), rows=rows,
                          scope='Selected two-turn neighbors of control A only. '
                          'Missing solutions are unknown. No full-slice claim.'), indent=2))


if __name__ == '__main__':
    main()
