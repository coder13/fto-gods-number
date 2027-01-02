"""Check frozen nested-factor inputs and convolve their constructive costs."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path

from family_wave_mixed_incidence_verify import AS, BS
from model import moves, play, require, solved

HERE = Path(__file__).resolve().parent
DEFAULT = HERE / "results/nested-factors-v1"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=DEFAULT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(not args.output.exists(), "fresh output")
    d = args.directory
    bank = json.loads(gzip.decompress((d / "banks-ab.json.gz").read_bytes()))
    require(bank["projection"] == "AB", "both centre palettes")
    sites = tuple(AS) + tuple(BS)
    require(len(set(sites)) == 24 and set(sites) == set(range(36, 60)), "partition")
    for move in moves:
        require(set(move[24:36]) == set(range(24, 36)) and
                {move[i] for i in AS} == set(AS) and
                {move[i] for i in BS} == set(BS), "invariant projections")

    centre_hist = Counter()
    centre_seen = set()
    for row in bank["center"]:
        key = bytes.fromhex(row["state"])
        word = [int(c, 16) for c in row["scramble"]]
        s = play(solved, word)
        require(s[:36] == solved[:36] and bytes(s[i] for i in sites) == key
                and len(word) <= 12 and key not in centre_seen, "centre witness")
        centre_seen.add(key)
        centre_hist[len(word)] += 1
    require({str(k): v for k, v in centre_hist.items()} == bank["center_hist"], "centre histogram")

    corner_hist = Counter()
    corner_seen = set()
    for row in bank["corner"]:
        key = bytes.fromhex(row["state"])
        word = [int(c, 16) for c in row["scramble"]]
        require(play(solved, word) == key and key[24:] == solved[24:]
                and len(word) <= 18 and key not in corner_seen, "corner witness")
        corner_seen.add(key)
        corner_hist[len(word)] += 1
    require({str(k): v for k, v in corner_hist.items()} == bank["corner_hist"], "corner histogram")

    edge = json.loads((d / "edge-hist.json").read_text())
    uh = edge["histogram"]
    require(sum(uh) == edge["states"] == 239500800 and
            edge["checked_arcs"] == 16 * edge["states"], "edge census")
    # Independent small-depth BFS on raw edge arrangements.
    em = [bytes(i - 24 for i in m[24:36]) for m in moves]
    layer = {bytes(range(12))}
    seen = set(layer)
    for depth in range(1, 6):
        layer = {p.translate(e + bytes(244)) for p in layer for e in em} - seen
        require(len(layer) == uh[depth], "shallow edge BFS")
        seen.update(layer)

    conjugates = json.loads((d / "center-conjugates.json").read_text())
    vh = conjugates["hist"]
    require(sum(vh) == conjugates["distinct"] and vh[0] == 1, "conjugate census")
    require(all(sum(vh[:i+1]) >= sum(centre_hist[j] for j in range(i+1))
                for i in range(13)), "conjugates include original bank")

    def convolve(v):
        result = [0] * 24
        for a, na in enumerate(uh):
            for b, nb in enumerate(v):
                for c, nc in corner_hist.items():
                    if a + b + c <= 23:
                        result[a+b+c] += na * nb * nc
        return result

    basic = convolve([centre_hist[i] for i in range(13)])
    extended = convolve(vh)
    n = sum(extended)
    out = {
        "edge_states": sum(uh), "center_states": sum(vh),
        "corner_states": sum(corner_hist.values()),
        "unconjugated_fixed_frame_states": sum(basic),
        "fixed_frame_states": n, "cost_histogram": extended,
        "minimum_symmetry_classes_in_selected_set": (n + 575) // 576,
        "maximum_overlap_with_prior_2277675_classes": 2277675,
        "minimum_classes_outside_that_prior": max(0, (n + 575) // 576 - 2277675),
        "scope": "Selected constructive products, fixed frame. Each factor is distinguished "
                 "by its invariant projection. The class bound divides by at most 576; "
                 "it is not an exact orbit count or novelty against all historical inventories. "
                 "Edge and conjugate histograms are native computational inputs.",
        "input_sha256": {name: sha256((d / name).read_bytes()).hexdigest()
                         for name in ("banks-ab.json.gz", "edge-hist.json",
                                      "center-conjugates.json")},
    }
    args.output.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
