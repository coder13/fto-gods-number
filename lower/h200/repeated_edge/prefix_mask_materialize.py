"""Materialize and dual-replay complete pooled targets from the bounded panel."""
import argparse
import gzip
import hashlib
import json
import time
from collections import defaultdict
from pathlib import Path
from prefix_mask_screen import PrefixMasks, sources, ROOT, play, identity
from model import corner_tree, moves, step, frames
from neighbor_transfer import body_image
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from dual_replay import DualVerifier

ALL = (1 << 11520) - 1


def canonical(body):
    return min(body_image(body, p, c) for p, c in ACTIONS)


def main(output):
    tick = time.perf_counter()
    src = sources(114, 4)
    engine = PrefixMasks()
    corners = sorted(corner_tree())
    ci = {c: i for i, c in enumerate(corners)}
    pairs = [(a, b) for a in range(16) for b in range(16) if a % 8 != b % 8]
    groups = [engine.groups(w) for _, _, w, _ in src]
    masks = [[engine.missing(pair, g) for pair in pairs] for g in groups]
    offers = defaultdict(list)
    for si, (_, body, _, _) in enumerate(src):
        for pi, pair in enumerate(pairs):
            moved = play(bytes(24) + body, pair)[24:]
            images = [body_image(moved, p, c) for p, c in ACTIONS]
            key = min(images)
            for act, im in enumerate(images):
                if im == key:
                    offers[key].append((si, pi, act))
    output.mkdir(parents=True, exist_ok=False)
    known = {body for _, body, _, _ in src}
    for f in (ROOT / "lower/h200/results/global-return-completed.tsv",
              ROOT / "lower/h200/results/family-wave/seams-additional.txt"):
        for line in f.read_text().splitlines():
            known.add(bytes.fromhex(line.split()[0]))
    complete = []
    with DualVerifier() as verifier:
        for body, entries in offers.items():
            if len(entries) < 2:
                continue
            residual = ALL
            selected = {}
            for si, pi, act in entries:
                pair = pairs[pi]
                p, c = ACTIONS[act]
                table = c + bytes(range(60, 256))
                missing = masks[si][pi]
                _, source_body, words, _ = src[si]
                rename = tuple(moves.index(step(bytes(p.index(j) for j in identity), step(m, p)))
                               for m in moves)
                back = tuple(m ^ 8 for m in reversed(pair))
                for j, w in enumerate(words):
                    if (missing >> j) & 1:
                        continue
                    moved = play(corners[j] + source_body, pair)
                    target = transform(moved, p, c)
                    dest = ci[target[:24]]
                    assert target[24:] == body
                    if not (residual >> dest) & 1:
                        continue
                    if len(w) <= 21:
                        sol = back + w
                    else:
                        v, k = engine.rewrite(pair, w[:3], len(w))
                        sol = v + w[k:]
                    sol = tuple(rename[m] for m in sol)
                    assert len(sol) <= 23 and play(target, sol) in frames
                    selected[dest] = (target, sol)
                    residual ^= 1 << dest
                if not residual:
                    break
            if residual:
                continue
            for target, sol in selected.values():
                verifier.add(target, sol)
            raw = ("FTO1 " + body.hex() + "\n" + "".join(
                "".join(format(m, "x") for m in selected[i][1]) + "\n"
                for i in range(11520))).encode()
            name = hashlib.sha256(raw).hexdigest()
            (output / (name + ".txt.gz")).write_bytes(gzip.compress(raw, mtime=0))
            complete.append(dict(body=body.hex(), ledger_sha256=name,
                                 in_checked_prior_inventory=any(body_image(body, p, c) in known for p, c in ACTIONS)))
        count = verifier.verify()
    report = dict(complete=complete, dual_replayed=count,
                  seconds=round(time.perf_counter()-tick, 3),
                  scope="Prior inventory check covers the four source bodies, global-return-completed and seams-additional only. Other prior coverage remains to be checked.")
    (output / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    main(p.parse_args().output)
