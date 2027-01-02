"""One-turn transfers from the frozen 0198465b32a7 full-body certificate.

Positive-only experiment. All body minimizers are retained, including ties.
No solution is inferred for a missing target.
"""
from collections import defaultdict
import gzip
from hashlib import sha256
import json

from global_checker_free_body_audit import DATA, HERE, NAMES
from global_checker_two_turn import prepend
from inverse_six_test import conjugate
from model import corner_tree, frames, group_actions, play, require
from extend23 import check


def run():
    rows = gzip.decompress(DATA.read_bytes()).decode().splitlines()
    body = bytes.fromhex(rows[0].split()[1])
    corners = sorted(corner_tree())
    words = [tuple(int(c, 16) for c in w) if w != "-" else () for w in rows[1:]]
    require(len(words) == len(corners) == 11520, "source size")
    actions = [(p, c + bytes(196), conjugate(p)) for p, c in group_actions()]
    offers = defaultdict(dict)
    for move in range(16):
        target = play(bytes(24) + body, (move,))[24:]
        images = [bytes(target[j-24] for j in p[24:]).translate(c)
                  for p, c, _ in actions]
        low = min(images)
        ties = [a for a, image in zip(actions, images) if image == low]
        for corner, word in zip(corners, words, strict=True):
            solution = prepend(move ^ 8, word)
            if len(solution) > 23:
                continue
            state = play(corner + body, (move,))
            require(state[24:] == target, "body independence")
            for p, c, rename in ties:
                new_corner = bytes(c[state[j]] for j in p[:24])
                v = tuple(rename[m] for m in solution)
                old = offers[low].get(new_corner)
                if old is None or (len(v), v) < (len(old), old):
                    offers[low][new_corner] = v
    known = {bytes.fromhex(l.split()[0]) for name in NAMES
             for l in (HERE / f"results/global-{name}-completed.tsv").read_text().splitlines()}
    reports = []
    for b, solutions in sorted(offers.items()):
        for c, w in solutions.items():
            require(play(c+b, w) in frames, "native transfer")
        if len(solutions) == 11520:
            for c, w in solutions.items():
                check(c+b, w)
        reports.append(dict(body=b.hex(), covered_corners=len(solutions),
                            complete=len(solutions) == 11520,
                            named_match=b in known))
    return dict(source=body.hex(), source_scrambles=len(words),
                target_bodies=len(reports), reports=reports,
                scope="One-turn positive transfer with commuting reductions. "
                      "Native replay for all offers, dual replay for complete bodies. "
                      "Named match tests canonical keys against the listed files only.")


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
