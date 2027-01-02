"""All-frame bounded joins after literal prefixes of the known control scramble.

Only these prefixes are tested. A miss is not an unrestricted distance bound.
"""
from time import monotonic
import json
from global_checker_guard_boundary_join import words
from global_checker_guard_slice_seeds import ROOT, inv, transform
from model import moves, group_actions, play, solved, frames, step, undo
from family_wave_dual import check


def main():
    rows = json.loads((ROOT/'results/global-checker-guard-boundary.json').read_text())['rows']
    group = group_actions()
    targets = [transform(bytes.fromhex(r['state']), *group[r['control_transport']])
               for r in rows]
    w = tuple(int(c,16) for c in json.loads(
        (ROOT/'results/single-target/A23.json').read_text())['result']['scramble'])
    assert len(w) == 23
    start = monotonic()
    backs = []
    reverse_counts = []
    for dst in targets:
        table = {}
        count = 0
        for x, v in words(dst, 5):
            count += 1
            if x not in table or len(v) < len(table[x]):
                table[x] = v
        backs.append(table)
        reverse_counts.append(dict(words=count, states=len(table)))

    # Planted control checks direction and the all-frame join convention.
    f = frames[3]
    src, dst = play(f,w[:17]), play(f,w[:21])
    planted = {x: v for x,v in words(dst,2)}
    assert any(x in planted for x,_ in words(src,2))
    found, runs = {}, []
    for fi, f in enumerate(frames):
        for k in range(20,10,-1):
            limit = 21-k
            left, right = max(0,limit-5), min(5,limit)
            src = play(f,w[:k])
            count = 0
            hits = [False]*len(rows)
            for x, v in words(src,left):
                count += 1
                for i, table in enumerate(backs):
                    if hits[i] or i in found:
                        continue
                    tail = table.get(x)
                    if tail is None or len(tail) > right:
                        continue
                    scramble = w[:k]+v+tuple(undo(tail))
                    assert len(scramble) <= 21 and play(f,scramble) == targets[i]
                    r = rows[i]
                    p,c = group[r['control_transport']]
                    pi = inv(p)
                    cm = [moves.index(step(inv(pi),step(m,pi))) for m in moves]
                    sol = [cm[m] for m in undo(scramble)]
                    check(bytes.fromhex(r['state']), sol, 21)
                    found[i] = dict(frame=fi,prefix=k,
                                    solution=''.join(format(m,'x') for m in sol))
                    hits[i] = True
            runs.append(dict(frame=fi,prefix=k,forward_words=count,
                             left=left,right=right,hits=hits))
    return dict(scope='All 12 goal frames, literal control prefixes of lengths 11–20 only. '
                      'No unrestricted exclusion follows.',
                planted_control=True,reverse=reverse_counts,solutions=found,runs=runs,
                seconds=round(monotonic()-start,3))


if __name__ == '__main__':
    print(json.dumps(main(),indent=2))
