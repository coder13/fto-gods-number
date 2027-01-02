"""Independently verify replacement solutions and count only newly covered orbits."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from global_gaps import selected, answers, starts, ROOT
from extend23 import check
from positive import convert, stickers32
from model import frames, play, require, step
from emit_lean_family import packed
from neighbor_seeds import ACTIONS, transform_body
from run import fmt


def certificate(found):
    rows = sorted(found)
    require(rows, 'empty evidence')
    states = ',\n'.join(packed(col) for col in zip(*rows, strict=True))
    goals = packed(frames.index(play(x, found[x])) for x in rows)
    moves = ',\n'.join(packed(col) for col in zip(
        *(bytes(found[x]).ljust(23, b'\xff') for x in rows), strict=True))
    return f"""import Fto.Sliced
namespace Fto.Examples.Splice
open Fto.Sliced
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def starts : Rows := fun p => ([{states}] : List Nat).getD p 0
def batch : Batch := ⟨{len(rows)}, starts, {goals}, [{moves}]⟩
theorem valid : good batch = true := by decide +kernel
theorem covered (i : Fin {len(rows)}) : within (lane starts i.val) 23 := by
  have h := valid
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound batch h.2 i) (by decide)
#print axioms covered
end Fto.Examples.Splice
""".encode()


def audit(folder, files):
    gaps = ROOT/'global-ring-gaps.tsv'
    groups = selected(gaps, 128)
    workload = json.loads((ROOT/'global-workload.json').read_text())
    old = {bytes.fromhex(line.split()[0]) for line in
           (ROOT/'global-ring-completed.tsv').read_text().splitlines()}
    require(len(old) == workload['complete_native'] and old.isdisjoint(groups), 'bad baseline')
    candidates = {x for xs in groups.values() for x in xs}
    require(len(groups) == 577 and len(candidates) == 33227, 'wrong gap population')
    found = {}
    passes = []
    for file in files:
        hits = answers([file])  # validates every 60-site and physical 72-sticker replay
        require(hits.keys() <= candidates, 'hit outside residual')
        passes.append(dict(hits=len(hits), new=len(hits.keys()-found.keys()),
                           sha256=sha256(file.read_bytes()).hexdigest()))
        for x,w in hits.items():
            if x not in found or len(w) < len(found[x]):
                found[x] = w

    closed = []
    by_order = Counter()
    thresholds = json.loads((ROOT/'global-budget.json').read_text())['symmetry_thresholds']
    finished = Counter()
    remaining = Counter()
    affected = 0
    for b,xs in sorted(groups.items()):
        left = [x for x in xs if x not in found]
        remaining[len(left)] += 1
        if len(left) == len(xs):
            continue
        affected += 1
        if not left:
            closed.append(b)
        stabilizer = [a for i,a in enumerate(ACTIONS) if transform_body(b,i) == b]
        orders = {}
        for x in xs:
            k = sum(step(c,step(x,p)) == x for p,c in stabilizer)
            require(k and 48 % k == 0, 'invalid stabilizer')
            orders[x] = k
            if x in found:
                by_order[k] += 1
        for h in map(int,thresholds):
            if max(orders.values()) >= h and all(orders[x] < h for x in left):
                finished[h] += 1
    mass = sum(48//k * n for k,n in by_order.items())
    require(sum(by_order.values()) == len(found), 'overlap')
    require(len(closed) == remaining[0], 'bad family count')
    current = {k:workload[k] for k in
               ('complete_native','incomplete','partially_covered','untouched','total_families',
                'positions_within_23','unknown_positions','covered_state_orbits','unknown_state_orbits')}
    for a,b,delta in [('complete_native','incomplete',len(closed)),
                      ('positions_within_23','unknown_positions',mass),
                      ('covered_state_orbits','unknown_state_orbits',len(found))]:
        current[a] += delta
        current[b] -= delta
    current['partially_covered'] -= len(closed)
    require(current['complete_native']+current['incomplete'] == current['total_families']
            and current['incomplete'] == current['partially_covered'] + current['untouched'],
            'lost family mass')
    folder.mkdir(exist_ok=False)
    src = certificate(found)
    (folder/'Splice.lean').write_bytes(src)
    (folder/'wanted.txt').write_text(''.join(b.hex()+'\n' for b in closed))
    (folder/'extra.tsv').write_text(''.join(f'{x.hex()}\t{fmt(w)}\n' for x,w in sorted(found.items())))
    (folder/'remaining.txt').write_text(''.join(x.hex()+'\n' for x in sorted(candidates-found.keys())))
    # The earlier short list contains real 24-turn scrambles. Its hex
    # state can differ from the ledger representative by a frame change.
    earlier = list(starts(ROOT/'global-gaps-targets.tsv'))
    pending = {}
    for line in (ROOT/'global-gaps-pending.tsv').read_text().splitlines():
        name,raw,s = line.split()
        x,path,y = earlier[int(name.removeprefix('gap'))]
        require(s == path and raw == y.hex() and len(s)==24, 'bad archived scramble')
        if x in candidates:
            pending[x] = line
    require(len(pending) == workload['previous_batch_pending'], 'bad pending set')
    keep = [line for x,line in pending.items() if x not in found]
    (folder/'pending.tsv').write_text(''.join(line+'\n' for line in keep))
    turns = stickers32.moves()
    names = {convert.move(s):s for s in turns}
    with (folder/'shortened.tsv').open('x') as f:
        print('id','scramble','solution','turns',sep='\t',file=f)
        for x,line in pending.items():
            if x not in found:
                continue
            name,raw,s = line.split()
            y = bytes.fromhex(raw)
            check(y,found[x])
            scramble = [names[int(m,16)] for m in s]
            solution = [names[m] for m in found[x]]
            state = stickers32.SOLVED
            for m in scramble:
                state = step(state,turns[m])
            require(convert.project(state) == y, 'wrong scramble notation')
            for m in solution:
                state = step(state,turns[m])
            require(convert.project(state) in frames, 'wrong solution notation')
            print(name,' '.join(scramble),' '.join(solution),len(solution),sep='\t',file=f)
    slices = {}
    for key,base in thresholds.items():
        h = int(key)
        n = base['remaining_orbits'] - sum(n for k,n in by_order.items() if k>=h)
        f = base['remaining_families'] - finished[h]
        require(0<=f<=n, 'threshold mass')
        slices[h] = dict(remaining_orbits=n,remaining_families=f)
    return dict(baseline_sha256=sha256(gaps.read_bytes()).hexdigest(),
                lean_sha256=sha256(src).hexdigest(),
                input_families=len(groups),input_orbits=len(candidates),passes=passes,
                affected_families=affected,new_complete=len(closed),
                additional_positions=mass,additional_orbits=len(found),
                new_orbits_by_stabilizer=dict(sorted(by_order.items())),
                remaining_orbits=len(candidates)-len(found),
                remaining_24_turn_scrambles=len(keep),
                symmetry_thresholds=slices,
                remaining_by_gap_size=dict(sorted(remaining.items())),
                updated=current)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('files', nargs='+', type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.out, args.files), indent=2))
