"""Compare full and early-exit reference screens with the batched mask engine."""
import json
import sys
import time
from pathlib import Path
from prefix_mask_screen import PrefixMasks, sources, replacement, identity, play, frames
from model import corner_tree
from dual_replay import DualVerifier


def main():
    pairs = [(a, b) for a in range(16) for b in range(16) if a % 8 != b % 8]
    t = time.perf_counter()
    src = sources(114, 4)
    engine = PrefixMasks()
    groups = [engine.groups(words) for _, _, words, _ in src]
    prep = time.perf_counter() - t
    t = time.perf_counter()
    masks = [[engine.missing(pair, g) for pair in pairs] for g in groups]
    batched = time.perf_counter() - t
    t = time.perf_counter()
    passing = []
    for _, _, words, _ in src:
        order = sorted(set(w for w in words if len(w) >= 22), key=lambda w: (-len(w), w))
        passing.append([all(replacement(engine.paths, p, w) is not None for w in order)
                        for p in pairs])
    early = time.perf_counter() - t
    assert passing == [[m == 0 for m in row] for row in masks]
    t = time.perf_counter()
    for si in (0, 3):
        words = src[si][2]
        for pi in (0, 37, 112, 223):
            ref = sum(1 << j for j, w in enumerate(words)
                      if len(w) >= 22 and replacement(engine.paths, pairs[pi], w) is None)
            assert ref == masks[si][pi]
    full_control = time.perf_counter() - t
    t = time.perf_counter()
    corners = sorted(corner_tree())
    count = 0
    with DualVerifier() as verifier:
        for si, (_, body, words, _) in enumerate(src):
            for pi in (0, 37, 112, 223):
                pair = pairs[pi]
                local_count = 0
                for j, w in enumerate(words):
                    if len(w) < 22 or (masks[si][pi] >> j) & 1:
                        continue
                    v, k = engine.rewrite(pair, w[:3], len(w))
                    target = play(corners[j] + body, pair)
                    sol = v + w[k:]
                    assert play(target, sol) in frames and len(sol) <= 23
                    verifier.add(target, sol)
                    count += 1
                    local_count += 1
                    if local_count == 8:
                        break
        assert verifier.verify() == count
    replay = time.perf_counter() - t
    result = dict(rows=[r for r, _, _, _ in src], pairs=len(pairs),
        source_pair_masks=len(src)*len(pairs), setup_seconds=round(prep, 3),
        batched_full_seconds=round(batched, 3), reference_early_seconds=round(early, 3),
        full_reference_checks=8, full_reference_seconds=round(full_control, 3),
        dual_replayed=count, replay_seconds=round(replay, 3),
        passing_pairs=sum(sum(row) for row in passing),
        scope="Four frozen source families, all 224 ordered entrances. Early reference tests only full coverage, batched computes complete masks. No global credit.")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
