"""Exact corner + one full centre palette distance, modulo checked symmetries."""
import argparse
from array import array
from collections import Counter
from hashlib import sha256
import json
from math import factorial
from pathlib import Path
import random
import struct
import subprocess
import sys
import tempfile
import time

from family_wave_mixed_incidence_verify import AS
from global_checker_free_index import colour_rank
from model import allow, corner_tree, frames, group_actions, moves, play, require, solved, step

HERE = Path(__file__).resolve().parent


def run(samples, seed, compare, bench_starts, bundle):
    require(sys.byteorder == "little", "native tables require a little-endian host")
    start = time.monotonic()
    corners = sorted(corner_tree())
    ci = {c: i for i, c in enumerate(corners)}
    colours = sorted({solved[i] for i in AS})
    require(len(ci) == 11520 and len(colours) == 4, "factor sizes")

    def palette(s):
        return tuple(colours.index(s[i]) for i in AS)

    syms = [(p, c + bytes(196)) for p, c in group_actions()
            if {p[i] for i in AS} == set(AS) and {c[i] for i in colours} == set(colours)]
    require(len(syms) == 288, "symmetry count")
    for p, c in syms:
        ip = bytes(p.index(i) for i in range(60))
        require(all(step(ip, step(m, p)) in moves for m in moves), "move conjugation")
        require(all(step(c, step(f, p)) in frames for f in frames), "goal preservation")

    def corner_image(v, p, c):
        return bytes(v[p[i]] for i in range(24)).translate(c)

    cm = [[ci[bytes(v[m[i]] for i in range(24))] for m in moves] for v in corners]
    cs = [[ci[corner_image(v, p, c)] for p, c in syms] for v in corners]
    minima = [min(row) for row in cs]
    reps = [i for i, low in enumerate(minima) if low == i]
    rid = {v: i for i, v in enumerate(reps)}
    ties = [[g for g, v in enumerate(row) if v == low] for row, low in zip(cs, minima)]
    sp = [[AS.index(p[i]) for i in AS] for p, _ in syms]
    sc = [[colours.index(c[i]) for i in colours] for _, c in syms]
    mp = [[AS.index(m[i]) for i in AS] for m in moves]
    side = next((p, c + bytes(196)) for p, c in group_actions()
                if {p[i] for i in AS} != set(AS)
                and {c[solved[p[i]]] for i in AS} == set(colours))

    def center_image(v, g):
        return tuple(sc[g][v[j]] for j in sp[g])

    def canonical(corner, pal):
        r = minima[corner]
        p = min(colour_rank(center_image(pal, g)) for g in ties[corner])
        return rid[r] * 369600 + p

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        exe = tmp / "corner-palette"
        subprocess.run(["c++", "-O3", "-std=c++17", str(HERE/"global_checker_corner_palette.cpp"),
                        "-o", str(exe)], check=True)
        data = tmp / "input"
        with data.open("wb") as f:
            for table in (cm, cs):
                a = array("H", (x for row in table for x in row))
                require(a.itemsize == 2, "uint16")
                if sys.byteorder != "little": a.byteswap()
                a.tofile(f)
            for table in (mp, sp, sc):
                f.write(bytes(x for row in table for x in row))
            f.write(struct.pack("<I", len(frames)))
            for goal in frames:
                f.write(struct.pack("<HI", ci[goal[:24]], colour_rank(palette(goal))))
        # The native executable checks all quotient edges and descending paths.
        dist = tmp / "dist"
        with data.open("rb") as f:
            result = json.loads(subprocess.check_output([str(exe), str(dist)], stdin=f))
        raw = dist.read_bytes()
        require(len(raw) == len(reps)*369600, "distance table length")
        require(result["corner_representatives"] == len(reps), "representatives")
        require(sum(result["raw_mass_histogram"]) == len(corners)*369600, "raw projection mass")
        if compare or bench_starts:
            import corner_edge_colour_pattern as ce
            import edge_center_pattern as ec
            tables = []
            for module in (ce, ec):
                binary, table = tmp / (module.__name__ + "-exe"), tmp / (module.__name__ + "-db")
                subprocess.run(["c++", "-O3", "-std=c++17",
                                str(HERE / (module.__name__ + ".cpp")), "-o", str(binary)], check=True)
                module.build(binary, table)
                tables.append(table.read_bytes())
        bench = None
        if bench_starts:
            def put(name, data):
                (tmp / name).write_bytes(data)
            def shorts(rows):
                a = array("H", (x for row in rows for x in row))
                if sys.byteorder != "little": a.byteswap()
                return a.tobytes()
            put("moves", b"".join(moves))
            put("syms", b"".join(p+c for p,c in group_actions()[::36]))
            put("corners", b"".join(corners))
            put("sites", bytes(ec.SITES) + bytes(AS))
            put("colours", bytes(ec.COLORS.index(i) if i in ec.COLORS else 255 for i in range(60)))
            put("allow", allow)
            put("corner_edge_colour_pattern.bin", tables[0])
            put("edge_center_pattern.bin", tables[1])
            put("starts", b"".join(s+bytes([last]) for s,last in ce.make_starts(seed, bench_starts)))
            put("joint-cs", shorts(cs))
            put("joint-side", shorts([[ci[corner_image(v, *side)]] for v in corners]))
            put("joint-dist", raw)
            put("joint-sp", bytes(x for row in sp for x in row))
            put("joint-sc", bytes(x for row in sc for x in row))
            put("joint-sites", bytes(AS))
            put("joint-colours", bytes(colours.index(i) if i in colours else 255 for i in range(60)))
            put("joint-action", side[0] + side[1][:60])
            control_rng = random.Random(seed ^ 0xF7)
            controls = bytearray()
            for _ in range(500):
                s = play(solved, [control_rng.randrange(16) for _ in range(23)])
                controls.extend(s)
                controls.extend((raw[canonical(ci[s[:24]], palette(s))],
                                 raw[canonical(ci[corner_image(s[:24], *side)], palette(
                                     step(s, side[0]).translate(side[1])))]))
            put("joint-controls", controls)
            executable = tmp / "bench"
            subprocess.run(["c++", "-O3", "-std=c++17",
                            str(HERE/"global_checker_corner_palette_bench.cpp"),
                            "-o", str(executable)], check=True)
            bench = json.loads(subprocess.check_output([str(executable), str(tmp)], text=True))
            for mode in (False, True):
                rows = [r for r in bench if r["joint"] == mode]
                require(len({tuple(r["nodes"]) for r in rows}) == 1, "repeat tree")

    def distance(s):
        return raw[canonical(ci[s[:24]], palette(s))]

    require(all(distance(f) == 0 for f in frames), "goal distance")
    # Explicit unquotiented projected BFS independently checks the first layers.
    frontier = {(ci[f[:24]], palette(f)) for f in frames}
    seen = set(frontier)
    shallow = [len(frontier)]
    for d in range(1, 4):
        frontier = {(cm[c][m], tuple(p[j] for j in mp[m]))
                    for c, p in frontier for m in range(16)} - seen
        require(all(raw[canonical(c, p)] == d for c, p in frontier), "shallow distance")
        require(len(frontier) == result["raw_mass_histogram"][d], "shallow mass")
        seen.update(frontier)
        shallow.append(len(frontier))
    if bundle:
        bundle.mkdir(parents=True, exist_ok=False)
        def shorts(rows):
            a = array("H", (x for row in rows for x in row))
            if sys.byteorder != "little": a.byteswap()
            return a.tobytes()
        files = {
            "corners.bin": b"".join(corners),
            "corner-sym-u16le.bin": shorts(cs),
            "side-corner-u16le.bin": shorts([[ci[corner_image(v, *side)]] for v in corners]),
            "distance-u8.bin": raw,
            "palette-site-u8.bin": bytes(x for row in sp for x in row),
            "palette-colour-u8.bin": bytes(x for row in sc for x in row),
            "side-action-u8.bin": side[0] + side[1][:60],
        }
        for name, contents in files.items():
            (bundle / name).write_bytes(contents)
        manifest = dict(format="corner-palette-v1", sites=list(AS), colours=colours,
                        corner_count=11520, palette_count=369600, symmetry_count=288,
                        layout="distance[rank(min corner image)*369600 + min palette rank "
                               "among corner minimizers]; corner ranks are indices in corners.bin",
                        sha256={k: sha256(v).hexdigest() for k, v in files.items()})
        (bundle / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    rng = random.Random(seed)
    hist = {}
    marginal = {}
    all_syms = [(p, c + bytes(196)) for p, c in group_actions()]

    def image(s, action):
        p, c = action
        return step(s, p).translate(c)

    for depth in (5, 10, 15, 20, 23):
        values = Counter()
        comparison = Counter()
        for _ in range(samples):
            s = play(solved, [rng.randrange(16) for _ in range(depth)])
            h = distance(s)
            require(h <= depth, "physical scramble bound")
            for m in moves:
                require(abs(h-distance(step(s,m))) <= 1, "physical consistency")
            values[h] += 1
            if compare:
                new = max(h, distance(image(s, side)))
                old = 0
                for g in all_syms:
                    t = image(s, g)
                    old = max(old, tables[0][ce.project(t)], tables[1][ec.project(t)])
                comparison["joint_stronger"] += new > old
                comparison["baseline_stronger"] += old > new
                comparison["equal"] += new == old
                comparison["extra_cut_at_remaining_budget"] += old <= 23-depth < new
                comparison["combined_cut"] += max(old, new) > 23-depth
        hist[depth] = dict(sorted(values.items()))
        if compare: marginal[depth] = dict(comparison)
    result.update(symmetries=len(syms), corner_states=len(corners), palette_states=369600,
                  physical_samples_per_depth=samples, seed=seed, sample_histograms=hist,
                  explicit_shallow_mass=shallow,
                  comparison=marginal if compare else None,
                  native_bench=bench,
                  bench_starts=bench_starts,
                  comparison_scope=("Maximum of corner/one-edge/one-colour and two-edge/one-palette "
                                    "tables over all 576 symmetries versus joint corner/palette "
                                    "over both sides. Random walks, not production search." if compare else None),
                  seconds=round(time.monotonic()-start, 3),
                  scope="Exact joint projection only. Native quotient BFS and edge/descent "
                        "checks; no full-state coverage or Lean proof of the table.")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--samples", type=int, default=100)
    p.add_argument("--seed", type=int, default=23)
    p.add_argument("--compare", action="store_true")
    p.add_argument("--bench-starts", type=int, default=0)
    p.add_argument("--bundle", type=Path, help="write a new reusable table bundle")
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    out = json.dumps(run(a.samples, a.seed, a.compare, a.bench_starts, a.bundle), indent=2) + "\n"
    if a.output: a.output.write_text(out)
    print(out, end="")
