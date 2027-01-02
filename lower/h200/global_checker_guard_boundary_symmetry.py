"""Use the control's stabilizer to widen the literal-prefix short-tail test."""
from time import monotonic
import json
from global_checker_guard_boundary_join import words
from global_checker_guard_slice_seeds import ROOT, inv, transform
from model import moves, group_actions, play, solved, frames, step, undo
from family_wave_dual import check


def main():
    start = monotonic()
    rows = json.loads((ROOT/'results/global-checker-guard-boundary.json').read_text())['rows']
    group = group_actions()
    a = bytes.fromhex((ROOT/'results/single-target/A.tsv').read_text().split()[1])
    w = tuple(int(c,16) for c in json.loads(
        (ROOT/'results/single-target/A23.json').read_text())['result']['scramble'])
    assert play(solved,w) == a
    stabilizer = [(p,c) for p,c in group if transform(a,p,c) == a]
    targets = [transform(bytes.fromhex(r['state']), *group[r['control_transport']])
               for r in rows]
    images = {}
    for i,t in enumerate(targets):
        for gi,(p,c) in enumerate(stabilizer):
            u = transform(t,p,c)
            assert u not in images
            images[u] = (i,gi)
    # All goal frames are included. Each image corresponds to a transport
    # of the control path; the stabilizer fixes A but need not fix frame 0.
    found, counts = {}, {}
    for fi,f in enumerate(frames):
        for k in range(20,15,-1):
            n = 0
            for x,v in words(play(f,w[:k]),21-k):
                n += 1
                if x not in images:
                    continue
                i,gi = images[x]
                p,c = stabilizer[gi]
                pi,ci = inv(p),inv(c)
                cm = [moves.index(step(inv(pi),step(m,pi))) for m in moves]
                sol = [cm[m] for m in undo(w[:k]+v)]
                r = rows[i]
                q,d = group[r['control_transport']]
                qi = inv(q)
                cm2 = [moves.index(step(inv(qi),step(m,qi))) for m in moves]
                sol = [cm2[m] for m in sol]
                check(bytes.fromhex(r['state']),sol,21)
                found[i] = ''.join(format(m,'x') for m in sol)
            counts[f'{fi}:{k}'] = n
    return dict(scope='Control stabilizer images, all goal frames, literal prefixes '
                      '16–20 and arbitrary tails within budget. Not unrestricted.',
                stabilizer=len(stabilizer),distinct_target_images=len(images),
                solutions=found,forward_words=sum(counts.values()),runs=counts,
                seconds=round(monotonic()-start,3))


if __name__ == '__main__':
    print(json.dumps(main(),indent=2))
