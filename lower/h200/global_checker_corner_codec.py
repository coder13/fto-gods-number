"""Build a compact, checked codec for the labelled corner permutation group."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import struct

from model import identity, moves, play, require, solved

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--report", type=Path, required=True)
    a = ap.parse_args()
    require(not a.output.exists() and not a.report.exists(), "fresh outputs")
    pad = bytes(232)
    mul = lambda p, q: q.translate(p + pad)
    group = [identity[:24]]
    index = {group[0]: 0}
    generators = [m[:24] for m in moves]
    for p in group:
        for m in generators:
            q = mul(p, m)
            if q not in index:
                index[q] = len(group)
                group.append(q)
    require(len(group) == 11520, "labelled corner group")
    colors = [mul(solved[:24], p) for p in group]
    require(len(set(colors)) == len(group), "faithful solved-color orbit")
    transitions = [[index[mul(p, m)] for m in generators] for p in group]
    require(all(transitions[transitions[i][m]][m ^ 8] == i
                for i in range(len(group)) for m in range(16)), "inverse transitions")

    bank = json.loads(gzip.decompress(
        (HERE/"results/nested-factors-v1/banks-ab.json.gz").read_bytes()))
    corners = []
    for row in bank["corner"]:
        w = [int(c, 16) for c in row["scramble"]]
        p = play(identity, w)
        require(play(solved, w)[24:] == solved[24:], "corner colour fix")
        i = index[p[:24]]
        require(colors[i] == bytes.fromhex(row["state"])[:24], "corner color")
        corners.append((i, len(w)))
    require(len({i for i, _ in corners}) == 225, "corner bank")
    with a.output.open("wb") as f:
        for row in transitions:
            f.write(struct.pack("<16H", *row))
        f.write(struct.pack("<I", len(corners)))
        for i, cost in corners:
            f.write(struct.pack("<HB", i, cost))
        for i, _ in corners:
            for p in group:
                f.write(struct.pack("<H", index[mul(group[i], p)]))
    # Check the overlap of each translate of the corner bank with itself.
    kset = {group[i] for i, _ in corners}
    overlaps = Counter(sum(mul(group[i], p) in kset for i, _ in corners) for p in group)
    require(sum(n*c for n, c in overlaps.items()) == len(corners)**2,
            "translate double count")
    report = dict(corner_group=len(group), distinct_color_images=len(set(colors)),
                  corner_bank=len(corners), transition_checks=len(group)*16,
                  translate_overlap_histogram=dict(sorted(overlaps.items())),
                  translate_overlap_sum=sum(n*c for n, c in overlaps.items()),
                  expected_overlap_numerator=len(corners)**2,
                  expected_overlap_denominator=len(group),
                  sha256=sha256(a.output.read_bytes()).hexdigest(),
                  format="11520x16 uint16 right-move transitions; uint32 K count; "
                         "K pairs (uint16 id,uint8 cost); K x 11520 uint16 products k*g",
                  scope="Native finite group codec. Distinct labelled corner permutations "
                        "have distinct solved color images in this group.")
    a.report.write_text(json.dumps(report, indent=2)+"\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
