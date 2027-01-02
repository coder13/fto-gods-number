"""Measure occupied fixed-edge stripes in frozen repeated-edge receipts.

Select the largest observed fixed-row union deterministically, then split
by the opposite palette's actual orbit. No new solving or global credit.
"""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
from model import moves, solved

FACES = ((0, 1, 2, 5), (3, 4, 6, 7))


def row(body, side):
    # body = 12 edge bytes followed by the 24 centre bytes.
    return bytes(body[12 + 3*f + j] for f in FACES[side] for j in range(3))


def orbit(start, side):
    sites = [36 + 3*f + j for f in FACES[side] for j in range(3)]
    perms = [bytes(sites.index(moves[m][i]) for i in sites)
             for m in FACES[1-side]]
    found = {start}
    queue = [start]
    for x in queue:
        for p in perms:
            y = bytes(x[i] for i in p)
            if y not in found:
                found.add(y)
                queue.append(y)
    return found


def orbit_index(side):
    """Partition all balanced rows on this palette by actual face action."""
    template = bytes(solved[36 + 3*f + j] for f in FACES[side] for j in range(3))
    colours = sorted(set(template))
    if sorted(Counter(template).values()) != [3]*4:
        raise ValueError("Invalid palette")
    index = {}
    sizes = {}
    for a in combinations(range(12), 3):
        rem_a = sorted(set(range(12)) - set(a))
        for b in combinations(rem_a, 3):
            rem_b = sorted(set(rem_a) - set(b))
            for c in combinations(rem_b, 3):
                v = bytearray([colours[3]]*12)
                for places, colour in ((a,colours[0]), (b,colours[1]), (c,colours[2])):
                    for j in places:
                        v[j] = colour
                v = bytes(v)
                if v in index:
                    continue
                members = orbit(v, side)
                key = min(members)
                if any(x in index for x in members):
                    raise ValueError("Overlapping distinct orbits")
                index.update((x,key) for x in members)
                sizes[key] = len(members)
    if len(index) != 369600:
        raise ValueError("Incomplete orbit partition")
    return index, sizes


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--output", type=Path)
    p.add_argument("--densest-sector", action="store_true",
                   help="Build both complete centre orbit partitions and score every observed stripe.")
    args = p.parse_args()
    indexes = [orbit_index(side) for side in range(2)] if args.densest_sector else None
    sector_best = None
    best = None
    totals = Counter()
    edges = set()
    for folder in sorted(args.root.glob("pair-*")):
        report = json.loads((folder / "report.json").read_text())
        edge = report["edge"]
        if edge in edges:
            raise ValueError("Repeated edge requires cross-pair union")
        edges.add(edge)
        bodies = gzip.decompress((folder / "bodies.bin.gz").read_bytes())
        masks = [gzip.decompress((folder / f"bank{k}.mask.gz").read_bytes())
                 for k in range(2)]
        if len(bodies) != 4096*36 or len(set(bodies[i:i+36] for i in range(0,len(bodies),36))) != 4096:
            raise ValueError("Invalid body inventory")
        for k, mask in enumerate(masks):
            if len(mask) != 4096*1440 or hashlib.sha256(mask).hexdigest() != report["mask_sha256"][k]:
                raise ValueError("Invalid mask")
        counts = [defaultdict(int), defaultdict(int)]
        sector_counts = [defaultdict(int), defaultdict(int)]
        for i in range(4096):
            b = bodies[36*i:36*(i+1)]
            mask = (int.from_bytes(masks[0][1440*i:1440*(i+1)], "little") |
                    int.from_bytes(masks[1][1440*i:1440*(i+1)], "little"))
            n = mask.bit_count()
            totals["targets"] += n
            for side in range(2):
                fixed_row = row(b,side)
                counts[side][fixed_row] += n
                if indexes is not None and n:
                    other = row(b,1-side)
                    orbit_key = indexes[1-side][0][other]
                    sector_counts[side][fixed_row,orbit_key] += n
        if indexes is not None:
            for side in range(2):
                for (fixed_row, orbit_key), n in sector_counts[side].items():
                    size = indexes[1-side][1][orbit_key]
                    denominator = size * 11520
                    candidate = (Fraction(n, denominator), -edge, -side, fixed_row, orbit_key)
                    if sector_best is None or candidate > sector_best[0]:
                        sector_best = (candidate, dict(pair=folder.name, edge=edge, side=side,
                            fixed_row=fixed_row.hex(), opposite_orbit_key=orbit_key.hex(),
                            opposite_orbit_size=size, observed=n, targets=denominator,
                            holes=denominator-n))
        for side in range(2):
            for fixed, n in counts[side].items():
                key = (-n, edge, side, fixed.hex())
                if best is None or key < best[0]:
                    best = (key, folder, side, fixed)
    if best is None:
        raise ValueError("No pairs")
    key, folder, side, fixed = best
    bodies = gzip.decompress((folder / "bodies.bin.gz").read_bytes())
    masks = [gzip.decompress((folder / f"bank{k}.mask.gz").read_bytes()) for k in range(2)]
    observed = Counter()
    for i in range(4096):
        b = bodies[36*i:36*(i+1)]
        if row(b,side) != fixed:
            continue
        n = (int.from_bytes(masks[0][1440*i:1440*(i+1)], "little") |
             int.from_bytes(masks[1][1440*i:1440*(i+1)], "little")).bit_count()
        observed[row(b,1-side)] += n
    u = orbit(fixed, side)
    assigned = set()
    sectors = []
    for w in sorted(observed):
        if w in assigned:
            continue
        ws = orbit(w, 1-side)
        assigned.update(ws)
        hits = sum(observed.get(z,0) for z in ws)
        sectors.append(dict(opposite_orbit_size=len(ws), targets=len(ws)*11520,
                            observed=hits, holes=len(ws)*11520-hits))
    if sum(s["observed"] for s in sectors) != -key[0]:
        raise ValueError("Stripe accounting mismatch")
    result = dict(pairs=len(edges), raw_union=totals["targets"],
                  selection="maximum observed fixed row, then edge/side/row tie break",
                  pair=folder.name, edge=key[1], side=side, fixed_row=fixed.hex(),
                  fixed_row_orbit_size=len(u), observed_fixed_row=-key[0],
                  sectors=sorted(sectors,key=lambda s:(-s["observed"],s["opposite_orbit_size"])),
                  scope="Frozen native masks only; no new search, no historical dedup or Lean proof.")
    if sector_best is not None:
        fraction, details = sector_best
        result["densest_observed_stripe_sector"] = dict(**details,
            fraction_numerator=fraction[0].numerator,
            fraction_denominator=fraction[0].denominator,
            percent=float(fraction[0]*100))
        result["orbit_sizes"] = [dict(sorted(Counter(sizes.values()).items()))
                                 for _,sizes in indexes]
    out = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(out)
    print(out,end="")


if __name__ == "__main__":
    main()
