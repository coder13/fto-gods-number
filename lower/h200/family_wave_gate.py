"""Check the corner probes and reproduce both full-scan comparisons."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import struct
import subprocess

from family_wave_free import (ALPHABETS, BUCKETS, C, HERE, N, PALETTE, SAVED as FREE,
                              build, digest, encode, panel, projection)
from family_wave_many import CS, frames
from model import require

SAVED = HERE / "results/family-wave/gate"
SIZE = 24*N
ALPHA = [i for i in range(12, 36) if i not in PALETTE]
LOGS = ["direct", "test", "wide1", "held", "heldwide", "volume"]


def inputs():
    home = [CS.index(x[:24]) for x in frames]
    probes = home + Random(51123).sample([j for j in range(C) if j not in home], 52)
    require(len(set(probes)) == 64, "repeated probe")

    def shape(x):
        v = [x[i] for i in ALPHA]
        return tuple(v.index(c) for c in v)

    base = panel()[0]
    items, seen = [base], {shape(base)}
    rng = Random(61231)
    while len(items) < 128:
        x = bytearray(base)
        labels = [x[i] for i in ALPHA]
        rng.shuffle(labels)
        for i, c in zip(ALPHA, labels):
            x[i] = c
        if shape(x) not in seen:
            seen.add(shape(x))
            items.append(bytes(x))
    return {"panel": encode(items), "heldout": encode(items[6:7]),
            "probes": "".join(f"{k}\n" for k in probes).encode(),
            "first": "".join(f"{k}\n" for k in probes[:6]).encode()}


def rank(x):
    counts = [3]*4
    ways, r = N, 0
    for j, i in enumerate(ALPHA):
        k = ALPHABETS[0].index(x[i])
        r += ways*sum(counts[:k])//(12-j)
        ways = ways*counts[k]//(12-j)
        counts[k] -= 1
    require(ways == 1, "unbalanced")
    return r


def rows(path):
    return [list(map(int, s.split())) for s in path.read_text().splitlines()]


def summarize(d):
    raw = inputs()
    probes = list(map(int, raw["probes"].split()))
    volume = list(map(int, (d/"wide1.volume").read_text().split()))
    single, wide = rows(d/"test.tsv"), rows(d/"wide1.panels")
    require(len(volume) == C and min(volume) >= 0, "volume")
    require(sum(volume) == 620772*12855170 + 508554*17135684, "factor product")
    require([r[0] for r in single] == probes, "corner order")
    prev = SIZE
    for k, v, a, b, h, left in single:
        require(v == volume[k] and 0 <= left <= min(prev, h) <= h <= a+b <= v, "narrow")
        prev = left
    expected = [rank(bytes.fromhex(x)) for x in raw["panel"].decode().splitlines()]
    require([r[0] for r in wide] == expected, "panel order")
    total = [[0]*3 for _ in range(6)]
    for row in wide:
        require(len(row) == 19, "panel size")
        prev = SIZE
        for j in range(6):
            a, h, left = row[1+3*j:4+3*j]
            require(0 <= left <= min(prev, h) and h <= min(a, SIZE), "wide")
            require(j or left == h, "first probe")
            prev = left
            for i, x in enumerate([a, h, left]):
                total[j][i] += x
    for j, (k, v, a, b, h, left) in enumerate(single[:6]):
        require(wide[0][1+3*j:4+3*j] == [a+b, h, left] and total[j][0] <= v, "cross-check")
    return dict(inputs={k: sha256(v).hexdigest() for k, v in raw.items()},
                tables={f: digest(d/f) for f in ["test.tsv", "wide1.panels", "wide1.volume"]},
                fixed_edge_families=N*N, products=sum(volume),
                minimum=[volume.index(min(volume)), min(volume)],
                maximum=[volume.index(max(volume)), max(volume)],
                tested_families=len(wide)*SIZE, probes=probes[:6], totals=total,
                distinct_starts=sum(t[1] for t in total), aligned_hits=sum(r[4] for r in single[:12]),
                other_hits=sum(r[4] for r in single[12:]))


def check_factors(factors):
    prior = json.loads((FREE/"result.json").read_text())
    for name, h in prior["factors"].items():
        require(digest(factors/name) == h, "path list " + name)
    return prior


def verify(d, factors):
    prior = check_factors(factors)
    for name, data in inputs().items():
        require((d/name).read_bytes() == data, name)
    result = summarize(d)
    require(digest(d/"direct.counts") == prior["counts"], "prior control")
    require(digest(d/"independent") == digest(d/"wide1.volume") == digest(d/"heldwide.volume"),
            "forward vs inverse count")
    require(rows(d/"heldwide.panels") == rows(d/"wide1.panels")[6:7], "second panel")
    result["controls"] = {}
    for direct, tag, n in [("direct", "test", 64), ("held", "heldwide", 6)]:
        raw = (d/(tag+".bits")).read_bytes()
        require(len(raw) == n*SIZE//8 and raw == (d/(direct+".bits")).read_bytes(), "control bits")
        if n == 64:
            require(raw[:6*SIZE//8] == (d/"wide1.bits").read_bytes(), "wide bits")
            counts = [r[-2:] for r in rows(d/"test.tsv")]
        else:
            row = rows(d/"heldwide.panels")[0]
            counts = [row[2+3*i:4+3*i] for i in range(n)]
        current = -1
        for i in range(n):
            hit = int.from_bytes(raw[i*SIZE//8:(i+1)*SIZE//8], "little")
            current &= hit
            require([hit.bit_count(), current.bit_count()] == counts[i], "popcount")
            if n == 6 and i == 3:
                require(current.bit_count() == 1, "second panel survivor")
                pos = current.bit_length()-1
                with (d/"held.counts").open("rb") as f:
                    f.seek(6*pos)
                    result["survivor"] = [pos, *struct.unpack("<HHH", f.read(6))]
        result["controls"][direct] = [sha256(raw).hexdigest(), digest(d/(direct+".counts"))]
    return result


def run(d, factors, screen_only):
    build(d)
    (d/"physical").write_bytes(projection())
    (d/"control").write_bytes(encode(panel()))
    for key, data in inputs().items():
        (d/key).write_bytes(data)

    def compile_one(name, src):
        subprocess.run(["c++", "-O3", "-std=c++17", "-march=native", "-pthread",
                        HERE/f"family_wave_{src}.cpp", "-o", d/name], check=True)

    if factors is None:
        factors = d
        compile_one("paths", "free_paths")
        subprocess.run([d/"paths", "model", "control", "g", *map(str, BUCKETS)], cwd=d, check=True)
    check_factors(factors)
    compile_one("wide", "gate_wide")

    def stage(name, binary, *args):
        print(name, flush=True)
        with (d/(name+".log")).open("x") as out:
            subprocess.run([d/binary, "model", "physical", *args, "3",
                            *(factors/f"g{g}" for g in BUCKETS)], cwd=d, check=True, stderr=out)
    if screen_only:
        stage("wide1", "wide", "panel", "first", "wide1")
        for name in ["wide1.panels", "wide1.volume"]:
            require(digest(d/name) == digest(SAVED/name), "screen " + name)
        return
    for name, src in [("direct", "gate_control"), ("gate", "gate"), ("volume", "gate_volume")]:
        compile_one(name, src)
    stage("direct", "direct", "control", "direct", "probes")
    stage("test", "gate", "control", "probes", "test")
    stage("wide1", "wide", "panel", "first", "wide1")
    stage("held", "direct", "heldout", "held", "first")
    stage("heldwide", "wide", "heldout", "first", "heldwide")
    stage("volume", "volume", "control", "independent")
    return verify(d, factors)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run", type=Path, help="fresh output directory, runs all native comparisons")
    p.add_argument("--factors", type=Path, help="reuse path lists from family_wave_free.py")
    p.add_argument("--screen-only", action="store_true", help="only run the 128-panel screen and volume")
    args = p.parse_args()
    result = json.loads((SAVED/"result.json").read_text())
    summary = summarize(SAVED)
    require(summary == {k: v for k, v in result.items() if k not in ["controls", "survivor"]},
            "saved tables")
    if args.run:
        actual = run(args.run.resolve(), args.factors and args.factors.resolve(), args.screen_only)
        if not args.screen_only:
            require(actual == result, "native controls")
    elif args.factors or args.screen_only:
        p.error("--factors and --screen-only require --run")
    print("Families screened", summary["tested_families"], "passing each successive check",
          [r[2] for r in summary["totals"]])


if __name__ == "__main__":
    main()
