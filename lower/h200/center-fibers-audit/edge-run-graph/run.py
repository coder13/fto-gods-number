"""Rebuild the edge-only alternating-run census and its independent audits."""
from collections import Counter
from pathlib import Path
import argparse
import json
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
H = HERE.parents[1]
sys.path.insert(0, str(H))
from model import frames, group_actions, identity, moves, play, step, undo
from audit_rows import physical_maps, physical_play
from positive import convert, stickers32

A, B = (0, 1, 2, 5), (3, 4, 6, 7)
BOARDS = (A, B)
CAP = 40


def mul(p, q):
    return bytes(p[i] for i in q)


def inv(p):
    return bytes(p.index(i) for i in range(len(p)))


def edge(p):
    return bytes(i - 24 for i in p[24:36])


def parity(p):
    return sum(a > b for i, a in enumerate(p) for b in p[i + 1:]) % 2


def image(x, p, c):
    return bytes(c[24 + x[p[i] - 24]] - 24 for i in range(24, 36))


def expand(side, index):
    out = []
    for f in BOARDS[side]:
        t, index = index % 3, index // 3
        if t:
            out.append(f if t == 1 else f + 8)
    assert index == 0
    return out


def invoke(exe, text, *args):
    return subprocess.run([str(exe), *map(str, args)], input=text, text=True,
                          capture_output=True, check=True, timeout=CAP).stdout


def main(out):
    assert __debug__
    em, goals = [edge(m) for m in moves], [edge(f) for f in frames]
    assert len(set(goals)) == 12 and all(parity(p) == 0 for p in em + goals)
    for board in BOARDS:
        supports = [{i for i in range(12) if em[f][i] != i} for f in board]
        assert all(len(s) == 3 for s in supports)
        assert len(set.union(*supports)) == 12
        assert all(mul(em[f], em[f]) == em[f + 8] for f in board)
        assert all(mul(em[f], em[g]) == mul(em[g], em[f]) for f in board for g in board)
    turns = {m: i for i, m in enumerate(moves)}
    sym = []
    for p, c in group_actions():
        pi = inv(p)
        rename = [turns[mul(pi, mul(m, p))] for m in moves]
        sides = {rename[f] % 8 for f in A}
        assert sides in (set(A), set(B))
        assert {rename[f] % 8 for f in B} == (set(B) if sides == set(A) else set(A))
        goal_map = [frames.index(bytes(c[f[p[i]]] for i in range(60))) for f in frames]
        sym.append((p, c, rename, goal_map))
    text = ''.join(' '.join(map(str, p)) + '\n' for p in em + goals)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for name in ('edge_graph', 'shallow_audit', 'five_run_audit', 'price_six', 'turn_run_tradeoff'):
            subprocess.run(['c++', '-O3', '-std=c++17', str(HERE / (name + '.cpp')),
                            '-o', str(tmp / name)], check=True, timeout=CAP)
        hardfile = tmp / 'hard.bin'
        graph_lines = invoke(tmp / 'edge_graph', text, 0, hardfile).splitlines()
        graph, hist = map(json.loads, graph_lines)
        # The graph counts goals as one-run endpoints. Give them distance zero.
        counts = hist['edge_hist_with_goal_at_1']
        counts[0] -= len(goals)
        counts.insert(0, len(goals))
        assert sum(counts) == 239500800 and len(counts) == 7
        assert graph['discovered'] == graph['processed'] == 5913600
        raw = hardfile.read_bytes()
        hard = {raw[i:i + 12] for i in range(0, len(raw), 12)}
        assert len(raw) == 12 * len(hard) and len(hard) == counts[6]
        shallow = json.loads(invoke(tmp / 'shallow_audit', text))
        assert shallow['cumulative'] == [sum(counts[:i + 1]) for i in range(4)]
        audit = json.loads(invoke(tmp / 'five_run_audit', text, hardfile))
        assert audit['five_run_hits'] == 0
        reps, routes = [], {}
        for x in sorted(hard):
            if x in routes:
                continue
            k = len(reps)
            reps.append(x)
            for j, (p, c, _, _) in enumerate(sym):
                y = image(x, p, c)
                assert y in hard
                routes.setdefault(y, (k, j))
        assert len(routes) == len(hard) and len(reps) == 4
        more = str(len(reps)) + '\n' + ''.join(' '.join(map(str, x)) + '\n' for x in reps)
        priced = json.loads(invoke(tmp / 'price_six', text + more))
        tradeoff = json.loads(invoke(tmp / 'turn_run_tradeoff', text + more))

    geo = physical_maps()
    geo_goals = {convert.project(y): y for r in stickers32.frames()
                 if (y := step(stickers32.SOLVED, r))}
    assert set(geo_goals) == set(frames)
    rows, orbit_sizes = [], Counter()
    for k, x in enumerate(reps):
        r = priced['rows'][k]
        word = [m for j, h in enumerate(r['path']) for m in expand(r['side'] ^ (j % 2), h)]
        assert len(word) == r['turns']
        assert edge(play(frames[r['goal']], word)) == x
        orbit_sizes[k] = sum(v[0] == k for v in routes.values())
        t = tradeoff['rows'][k]
        assert t['turns'] == 10
        assert edge(play(frames[t['goal']], t['word'])) == x
        rows.append(dict(edge=x.hex(), orbit_size=orbit_sizes[k], turns_at_six_runs=r['turns'],
                         goal_frame=r['goal'], starting_board=r['side'], run_indices=r['path'],
                         shortest_turns=t['turns'], minimum_runs_at_shortest=t['minimum_runs'],
                         shortest_goal=t['goal'], shortest_word=t['word']))
    records, shortest_records = [], []
    for x, (k, j) in sorted(routes.items()):
        p, c, rename, goal_map = sym[j]
        r = priced['rows'][k]
        base = [m for n, h in enumerate(r['path']) for m in expand(r['side'] ^ (n % 2), h)]
        word = [rename[m] for m in base]
        g = goal_map[r['goal']]
        y = play(frames[g], word)
        assert edge(y) == x and len(word) == r['turns']
        physical = physical_play(geo_goals[frames[g]], word, geo)
        assert convert.project(physical) == y
        records.append(x.hex() + '\t' + str(len(word)) + '\t' + str(g) + '\t' +
                       ''.join(format(m, 'x') for m in word))
        t = tradeoff['rows'][k]
        tw = [rename[m] for m in t['word']]
        tg = goal_map[t['goal']]
        ty = play(frames[tg], tw)
        assert edge(ty) == x and len(tw) == t['turns']
        assert sum(1 for i, m in enumerate(tw) if i == 0 or
                   (m % 8 in A) != (tw[i - 1] % 8 in A)) == t['minimum_runs']
        assert convert.project(physical_play(geo_goals[frames[tg]], tw, geo)) == ty
        shortest_records.append(x.hex() + '\t' + str(len(tw)) + '\t' +
                                str(t['minimum_runs']) + '\t' + str(tg) + '\t' +
                                ''.join(format(m, 'x') for m in tw))
    b = bytes.fromhex((HERE.parent / 'boundary-b/cases/B03.tsv').read_text().split()[1])
    b03_hard = edge(b) in hard
    summary = dict(
        scope='Edge projection only. Exact minimum alternating runs and minimum turns at <=6 runs.',
        edge_permutations=239500800, goal_frames=12, run_histogram=counts,
        coset_vertices=graph['processed'], vertex_layers=graph['layers'],
        shallow_independent_audit=shallow, five_run_independent_audit=audit, six_run_price_probes=priced['probes'],
        six_run_hard_orbits=rows, hard_turn_histogram=dict(sorted(Counter(
            priced['rows'][k]['turns'] for k, _ in routes.values()).items())),
        hard_physical_replays=len(records), shortest_physical_replays=len(shortest_records),
        hard_shortest_turn_histogram=dict(sorted(Counter(
            tradeoff['rows'][k]['turns'] for k, _ in routes.values()).items())),
        hard_minimum_runs_at_shortest_histogram=dict(sorted(Counter(
            tradeoff['rows'][k]['minimum_runs'] for k, _ in routes.values()).items())),
        full_states_per_edge=11520 * 369600 ** 2,
        full_states_with_hard_edge=len(hard) * 11520 * 369600 ** 2,
        hard_states_per_literal_selected_slice=len(hard) * 11520 * 369600,
        b03_edge_is_hard=b03_hard,
    )
    out.mkdir(parents=True, exist_ok=True)
    (out / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    (out / 'hard.tsv').write_text('\n'.join(records) + '\n')
    (out / 'shortest.tsv').write_text('\n'.join(shortest_records) + '\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    main(p.parse_args().output)
