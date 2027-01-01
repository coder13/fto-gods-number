"""Replay the arithmetic in the research history with Python 3.10+.

The input counts and timings are observations. We regenerate the 9,072
edge assignments, not the search that counted the blocks and their gaps.
"""
import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from operator import itemgetter
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lower/h200"))
sys.path.insert(0, str(HERE.parents[1] / "upper"))
from convert import move as physical_turn
from model import (allow, frames, group_actions, moves, play, require, rotations,
                   solved, step, tables, undo)

CORNERS = 11_520
BLOCK = 81 * CORNERS
MONTH = 720 * 3600
YEAR = 365 * 24


def lower_bound_records(data):
    """Find gaps in the archived paths. Completeness of the search is external."""
    corners = [solved[:24]]
    legal = set(corners)
    for row in corners:
        for move in moves:
            target = step(row, move[:24])
            if target not in legal:
                legal.add(target)
                corners.append(target)
    require(len(legal) == CORNERS, "corner enumeration")

    seen, direct = set(), set()
    body = None
    with (HERE / "paths22.tsv").open() as stream:
        for record in csv.DictReader(stream, delimiter="\t"):
            frame = int(record["frame"])
            word = tuple(int(c, 16) for c in record["word"])
            require(0 <= frame < 12 and len(word) <= 22 and word not in seen,
                    "invalid depth-22 path")
            seen.add(word)
            start = play(frames[frame], undo(word))
            if body is None:
                body = start[24:]
            require(start[24:] == body and play(start, word) == frames[frame],
                    "path does not solve the common body")
            direct.add(start[:24])
    require(len(seen) == 12514 and len(direct) == 7204, "CPU record counts")
    sym = [(p, c) for p, c in group_actions()
           if step(c, step(bytes(24) + body, p))[24:] == body]

    def images(row):
        return {step(c, step(row, p[:24])) for p, c in sym}

    hits = {image for row in direct for image in images(row)}
    gaps = legal - hits
    example = data["distance23"]
    require(hits <= legal and len(gaps) == 4 and
            {r.hex() for r in gaps} == set(example["corner_solutions"]), "wrong gaps")
    for row in gaps:
        word = list(map(physical_turn, example["corner_solutions"][row.hex()].split()))
        require(len(word) == 23 and play(row + body, word) in frames, "gap solution")
    classes = []
    for text in example["scrambles"]:
        scramble = list(map(physical_turn, text.split()))
        start = play(solved, scramble)
        rows = [step(start, p) for p in rotations if step(start, p)[24:] == body]
        require(len(scramble) == 23 and len(rows) == 1, "scramble alignment")
        classes.append(images(rows[0][:24]))
    require(list(map(len, classes)) == [1, 3] and set.union(*classes) == gaps,
            "scramble orbits")
    print(f"CPU paths {len(seen):,}    Direct corners {len(direct):,}    "
          f"With symmetry {len(hits):,}    Remaining {len(gaps)} (1 + 3)")
    return sorted(legal)


def census(observations):
    # Restoring the size of each orbit is a check on the supplied histogram.
    edges = math.factorial(12) // 2
    palette = math.factorial(12) // math.factorial(3)**4
    bodies = edges * palette**2 // 12
    positions = bodies * CORNERS

    def count(kind, mass, group_size):
        hist = observations["stabilizers"][kind + "_classes_by_stabilizer"]
        require(all(group_size % int(h) == 0 for h in hist), "bad stabilizer")
        reconstructed = sum(n * (group_size // int(h)) for h, n in hist.items())
        require(reconstructed == mass, "bad orbit mass for " + kind)
        return sum(hist.values())

    edge_classes = count("edge", edges, 576)
    families = count("body", bodies, 48)
    orbits = count("full_state", positions, 48)
    require(edge_classes == 416_888 and families == 56_800_010_473_823_856,
            "wrong denominator")
    require(orbits == 654_336_112_126_691_174_304, "wrong position census")
    print(f"Rotation classes {positions:,}    Full symmetry classes {orbits:,}")
    print(f"Body families {bodies:,}    After symmetry {families:,}")
    print(f"Edge classes {edge_classes:,}")
    return bodies, families, orbits


def old_models(data, bodies, families):
    # Count length-four openings after same-face and commuting-face rules.
    counts = [1] * 16
    for _ in range(3):
        counts = [sum(counts[i] * allow[16*i+j] for i in range(16)) for j in range(16)]
    openings = sum(counts)
    require(openings == 34_752, "opening count")
    clock = data["family_1245_elapsed_s"]
    per_opening = (clock["96"] - clock["24"]) / (96 - 24)
    hours = openings * per_opening / 3600
    jobs = data["schedule"]
    require(jobs["scan_bodies"] + jobs["paired_bodies_skipped"] == families,
            "inverse schedule")
    print(f"One opening {per_opening:.6f} s    Full scan model {hours:.6f} h")
    for name, n in (("Before symmetry (reconstruction)", bodies),
                    ("One scan per family", families),
                    ("Retain both directions", jobs["scan_bodies"]),
                    ("Paired colour templates", jobs["scan_palette_batches"]),
                    ("Refined templates", jobs["refined_batches"])):
        print(f"{name:34s} {n*hours:.6g} A40-hours    {n*hours/YEAR:.6g} years")
    mean = data["positive_search"]["mean_s"]
    print(f"Selected positive-search comparison {mean*families/3600/YEAR:.6g} years")
    warm = sum(float(r["Warm A40 median ms"]) for r in data["control_scan"]) / 1000
    closed = sum(int(r["Blocks closed in scan"]) for r in data["control_scan"])
    ideal_blocks = bodies // 48 // 81
    print(f"Controls, scan alone {warm:.7f} s    "
          f"ideal volume {ideal_blocks*warm/closed/86400:.2f} days")


def projected_search(data):
    # These three old models used 365.25 days per year and different work units.
    times = data["rtx_3050"]
    lengths = [1, 16, 208]
    for _ in range(3, 15):
        lengths.append(12 * (lengths[-1] + lengths[-2]))
    prefixes = lengths[14]
    require(prefixes == 4_532_738_665_807_872, "prefix count")
    rows = math.factorial(12) // 2 // 12 * 15400 // 48
    years = prefixes / (1000 * 365.25 * 86400)
    first = rows * times["row_ms_per_100000"] / 100000
    guided = (15400**2 / 48) * times["guided_ms_per_32768"] / 32768
    runs = times["prefix_and_reconstruction_ms_per_32768"]
    avg = sum(a + b for a, b in runs) / len(runs)
    cached = times["pattern_representatives"] * avg / 32768
    for label, per_prefix in (("rows", first), ("guided", guided), ("cached", cached)):
        print(f"RTX 3050 {label:7s} {per_prefix*years:,.0f} kernel-years")


def intersections(data):
    # Verify the reported duplicates, without assuming that this short list
    # proves the original overlap search exhaustive.
    found = set()
    mass = 0
    for line in (HERE / "collisions.tsv").read_text().splitlines():
        raw, order, a, b = line.split()
        position = bytes.fromhex(raw)
        for word in (a, b):
            path = [int(char, 16) for char in word]
            require(len(path) <= 23 and play(position, path) in frames, "collision route")
        images = [step(col, step(position, p)) for p, col in group_actions()]
        require(images.count(position) == int(order), "collision stabilizer")
        require(min(images) not in found, "repeated collision")
        found.add(min(images))
        mass += len(set(images)) // 12
    require(len(found) == 12 and mass == 528, "collision mass")
    raw = data["packed_overlap"]
    both = 2 * raw["preserving_rotation_classes"] - mass
    combined = (both + raw["weighted_increment"] + raw["full_family_rotation_classes"]
                - raw["family_intersection"])
    require(combined == 1_362_318_572_784, "combined audit")
    print(f"Collision mass {mass:,}    Packed union {both:,}    Subtotal {combined:,}")


def rows(filename):
    with (HERE / filename).open(newline="") as stream:
        return list(csv.DictReader(stream))


def panel_credits(timing):
    """Rebuild the edge keys in list, continuation and trit order."""
    tables()  # Check conjugation, frames and edge projections against the model.
    moves12 = [bytes(k-24 for k in m[24:36]) for m in moves]
    actions = [(itemgetter(*(k-24 for k in p[24:36])),
                bytes(k-24 for k in c[24:36]) + bytes(244)) for p, c in group_actions()]

    def canonical(edge):
        images = [bytes(perm(edge)).translate(labels) for perm, labels in actions]
        key = min(images)
        return key, images.count(key)

    seen = set()
    users = defaultdict(set)
    stats = Counter()
    lanes = rows("lanes.csv")
    require(len(lanes) == 8 * len(timing) == 112, "panel size")
    for i, record in enumerate(timing):
        start = bytes(int(c, 16) for c in record["edge"])
        require(sorted(start) == list(range(12)), "bad edge permutation")
        require(canonical(start) == (start, int(record["stabilizer"])), "source edge")
        require((i < 2) == (record["tier"] == "control"), "control order")
        for lane, face in enumerate((0, 1, 2, 5, 8, 9, 10, 13)):
            row = {k: int(v) for k, v in lanes[8*i + lane].items()}
            require(row["list_id"] == int(record["list_id"]) and row["lane"] == lane,
                    "lane alignment")
            fresh = 0
            for trit in range(81):
                edge = step(start, moves12[face])
                for j, turn in enumerate((3, 4, 6, 7)):
                    for _ in range(trit // 3**j % 3):
                        edge = step(edge, moves12[turn])
                key, order = canonical(edge)
                if order != 1:
                    tag = "stabilized"
                elif key in seen:
                    tag = "repeated"
                else:
                    tag = "fresh"
                    fresh += 1
                seen.add(key)  # Controls also consume first occurrences.
                if i >= 2:
                    stats[tag] += 1
                    if order == 1:
                        users[key].add(int(record["list_id"]))
            require(fresh == row["fresh"], "edge credit mismatch")
            if i < 2:
                continue
            covered = row["old"] + row["new"]
            remaining = row["gaps"] - row["repaired"]
            require(0 <= covered <= row["blocks"], "bad completion count")
            require(0 <= remaining <= (row["blocks"] - covered) * BLOCK, "bad gaps")
            stats["touched"] += row["blocks"]
            stats["closed"] += covered
            stats["complete"] += covered * fresh * CORNERS
            stats["retained"] += row["blocks"] * fresh * CORNERS
            stats["gaps"] += remaining
    shared = {key: ids for key, ids in users.items() if len(ids) > 1}
    stats["shared"] = len(shared)
    stats["partial"] = stats["retained"] - stats["gaps"]
    stats["optimistic"] = stats["touched"] * BLOCK
    expected = dict(fresh=7683, repeated=84, stabilized=9, shared=48,
                    touched=1_398_501_854, closed=137_329_928, gaps=2_403_345_389_718,
                    complete=126_629_346_228_480, partial=1_287_540_079_283_562)
    for key, value in expected.items():
        require(stats[key] == value, f"unexpected {key}")
    return stats, shared


def repeat_trial(data, shared, corners):
    """Replay the two sets of words in an independently reconstructed sample."""
    trial = data["repeat_edge_24967"]
    key = min(shared)
    ids = [job[0] for job in trial["lists"]]
    require(set(ids) == shared[key] == {223564, 341135}, "wrong source lists")
    rng = Random(20261231)
    bodies = set()
    while len(bodies) < 4096:
        s = bytearray(solved)
        s[24:36] = bytes(k + 24 for k in key)
        for faces in ((0, 1, 2, 5), (3, 4, 6, 7)):
            sites = [36 + 3*f + j for f in faces for j in range(3)]
            colours = [solved[i] for i in sites]
            rng.shuffle(colours)
            for i, value in zip(sites, colours):
                s[i] = value
        bodies.add(bytes(s[24:]))
    body_index = {b: i for i, b in enumerate(sorted(bodies))}
    corner_index = {c: i for i, c in enumerate(corners)}
    hits = [set(), set()]
    with (HERE / "edge24967.tsv").open() as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            bank = ids.index(int(row["list_id"]))
            f = int(row["frame"])
            path = [int(char, 16) for char in row["word"]]
            require(0 <= f < 12 and len(path) <= 23, "repeat path")
            state = play(frames[f], undo(path))
            bit = body_index[state[24:]] * CORNERS + corner_index[state[:24]]
            require(bit not in hits[bank] and play(state, path) == frames[f], "bad hit")
            hits[bank].add(bit)

    def merge(order):
        mask = bytearray(len(bodies) * CORNERS // 8)
        counts = []
        for bank in order:
            gain = 0
            for pos in hits[bank]:
                index, bit = divmod(pos, 8)
                if not mask[index] & (1 << bit):
                    mask[index] |= 1 << bit
                    gain += 1
            counts.append(gain)
        return hashlib.sha256(mask).hexdigest(), counts

    forward, a = merge([0, 1, 0])
    reverse, b = merge([1, 0, 1])
    require(forward == reverse == trial["mask_sha256"], "repeat bitmap")
    require(a == [4682, 5579, 0] and b == [5579, 4682, 0], "repeat counts")
    counts = Counter(pos // CORNERS for pos in hits[0] | hits[1])
    require(len(counts) == 2435 and max(counts.values()) == 324, "body counts")
    print(f"Repeat trial {a} and {b}    Same bitmap across {len(counts):,} bodies")


def report(data, timing, stats, orbits):
    def total(*names):
        return sum(Decimal(row[name]) for row in timing[2:] for name in names)

    inputs = sum(int(row["tokens"]) for row in timing[2:])
    generation = total("generation_s")
    device = total("pipeline_device_s")
    verification = total("pipeline_verify_s", "pipeline_hash_s")
    baseline = generation + total("cpu_pack_s", "baseline_device_s",
                                  "baseline_verify_s", "baseline_hash_s")
    warm = generation + device + verification
    require(inputs == 242_165_959 and warm == Decimal("21.6771342")
            and baseline == Decimal("83.2669856"), "timing totals")
    print(f"Held out {inputs:,} starts    {baseline} -> {warm} s    {baseline/warm:.3f}x")
    print(f"Generation {generation} s    Device {device} s    Verify {verification} s")
    print(f"Device replay {total('pipeline_replay_s')} s    "
          f"Scan {total('pipeline_scan_ms')/1000} s")
    for key in ("fresh", "repeated", "stabilized", "shared", "touched", "closed",
                "retained", "gaps"):
        print(f"{key:12s} {stats[key]:,}")
    print(f"Complete blocks {stats['closed']/stats['touched']:.5%}    "
          f"Covered within touched blocks {1-stats['gaps']/stats['optimistic']:.5%}")
    for key in ("complete", "partial", "optimistic"):
        seconds = warm * orbits / stats[key]
        print(f"{key:12s} {stats[key]:,} slots    {seconds/86400:,.2f} days    "
              f"{seconds/MONTH:.2f}x budget")
    partial = stats["partial"]
    free = data["stabilizers"]["edge_classes_by_stabilizer"]["1"]
    print(f"Same-yield 30-day target {MONTH*partial/orbits:.4f} s per panel")
    print(f"First-use panels at most {free//stats['fresh']}    "
          f"Partial panel equivalents needed {(orbits+partial-1)//partial:,}")
    pilot = data["body_6576"]
    require(sum(pilot["stages"].values()) == sum(pilot["lengths"].values())
            == pilot["distinct_full_state_orbits"] == CORNERS, "body 6576")
    repeat = data["repeated_edge_trial_v2"]
    require(sum(row["verified"] for row in repeat["rows"]) == repeat["unique"] == 24937,
            "three-pair replay")


if __name__ == "__main__":
    data = json.loads((HERE / "observations.json").read_text())
    corners = lower_bound_records(data)
    bodies, families, orbits = census(data)
    old_models(data, bodies, families)
    projected_search(data)
    intersections(data)
    timing = rows("timing.csv")
    stats, shared = panel_credits(timing)
    repeat_trial(data, shared, corners)
    report(data, timing, stats, orbits)
