"""Bounded pooling of exact prefix masks under physical body symmetries."""
import json
import time
from collections import defaultdict
from array import array
from prefix_mask_screen import PrefixMasks, sources, play, identity
from model import corner_tree, moves, step
from neighbor_transfer import body_image
from neighbor_seeds import ACTIONS

ALL = (1 << 11520) - 1


def main():
    tick = time.perf_counter()
    src = sources(114, 4)
    engine = PrefixMasks()
    corners = sorted(corner_tree())
    ci = {c: i for i, c in enumerate(corners)}
    pairs = [(a, b) for a in range(16) for b in range(16) if a % 8 != b % 8]
    groups = [engine.groups(w) for _, _, w, _ in src]
    masks = [[engine.missing(pair, g) for pair in pairs] for g in groups]
    prepared = time.perf_counter() - tick
    tick = time.perf_counter()
    offers = defaultdict(list)
    for si, (_, body, _, _) in enumerate(src):
        for pi, pair in enumerate(pairs):
            moved = play(bytes(24) + body, pair)[24:]
            images = [body_image(moved, p, c) for p, c in ACTIONS]
            key = min(images)
            # Every alignment to the canonical body matters if it has a stabilizer.
            acts = [i for i, im in enumerate(images) if im == key]
            offers[key].append((si, pi, acts))
    indexed = time.perf_counter() - tick
    tick = time.perf_counter()
    complete = 0
    mappings = {}
    improved = 0
    extra = 0
    multi = 0
    checked = 0
    for key, entries in offers.items():
        if sum(len(a) for _, _, a in entries) == 1:
            complete += masks[entries[0][0]][entries[0][1]] == 0
            continue
        multi += 1
        union = 0
        best = 0
        for si, pi, acts in entries:
            pair = pairs[pi]
            missing = masks[si][pi]
            best = max(best, 11520 - missing.bit_count())
            for act in acts:
                p, c = ACTIONS[act]
                cache_key = (pair, act)
                if cache_key not in mappings:
                    gather = step(step(moves[pair[0]], moves[pair[1]]), p)[:24]
                    table = c + bytes(range(60, 256))
                    mappings[cache_key] = array("H", (
                        ci[bytes(corner[j] for j in gather).translate(table)]
                        for corner in corners
                    ))
                mapping = mappings[cache_key]
                mapped = 0
                rem = missing
                while rem:
                    bit = rem & -rem
                    mapped |= 1 << mapping[bit.bit_length() - 1]
                    rem ^= bit
                assert mapped.bit_count() == missing.bit_count()
                union |= ALL ^ mapped
                checked += 1
        n = union.bit_count()
        complete += n == 11520
        improved += n > best
        extra += n - best
    print(json.dumps(dict(source_rows=[r for r, _, _, _ in src],
        source_entrances=len(src)*len(pairs), canonical_targets=len(offers),
        targets_with_multiple_alignments=multi, pooled_alignments=checked,
        improved_targets=improved, additional_corner_slots_vs_best_single=extra,
        complete_targets=complete, prepare_seconds=round(prepared, 3),
        indexing_seconds=round(indexed, 3), pooling_seconds=round(time.perf_counter()-tick, 3),
        scope="Conditional positive-only prefix transfers on four sources. Corner slots are per canonical target; no global unique credit or new family proof."), indent=2))


if __name__ == "__main__":
    main()
