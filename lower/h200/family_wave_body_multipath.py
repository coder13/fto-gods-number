"""Bounded two-scramble reuse pilot on the frozen body-6576 inventory."""
import argparse
import gzip
import json
import resource
import subprocess
import tempfile
from collections import Counter
from operator import itemgetter
from pathlib import Path
from time import perf_counter

from extend23 import check
from family_wave_body_pilot_audit import sha, unpack
from global_checker_target_ownership import Canonical
from model import allow, frames, group_actions, moves, play, require, undo


def decode(s):
    return tuple(int(c, 16) for c in s) if s != "-" else ()


def verify(x, w, source, pos, width):
    sx, sw = source
    goal = check(bytes.fromhex(sx), decode(sw))
    old, new = tuple(undo(decode(sw))), tuple(undo(decode(w)))
    size = len(new) - len(old) + width
    require(0 <= pos and pos + width <= len(old) and 0 <= size <= 6,
            "window bounds")
    require(new[:pos] == old[:pos] and new[pos + size:] == old[pos + width:],
            "window provenance")
    a = play(goal, old[:pos + width])
    b = play(goal, new[:pos + size])
    require(a[24:] == b[24:], "body alignment")
    require(play(goal, new) == x and check(x, decode(w)) == goal, "dual replay")


def write_rows(path, rows):
    path.write_bytes(gzip.compress("".join(s + "\n" for s in rows).encode(), mtime=0))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("snapshot", type=Path)
    p.add_argument("closure", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    raw = unpack(a.snapshot / "verified.tsv.gz")
    require(sha(raw) == json.loads((a.snapshot / "report.json").read_text())["verified_sha256"],
            "base digest")
    known = {}
    for line in raw.decode().splitlines():
        k, x, w = line.split()
        require(sha(bytes.fromhex(x)) == k, "base key")
        check(bytes.fromhex(x), decode(w))
        known[x] = w
    report = json.loads((a.closure / "report.json").read_text())
    raw = unpack(a.closure / "added.tsv.gz")
    require(sha(raw) == report["added_sha256"], "closure digest")
    for line in raw.decode().splitlines():
        x, w, *_ = line.split()
        require(x not in known, "duplicate closure key")
        check(bytes.fromhex(x), decode(w))
        known[x] = w
    originals = sorted(known.items())
    timings = {}
    with tempfile.TemporaryDirectory(prefix="fto-multipath-") as tmp:
        tmp = Path(tmp)
        def run(label, rows, engine):
            inp, out = tmp / (label + ".in"), tmp / (label + ".out")
            inp.write_text("\n".join([*(m.hex() for m in moves),
                *(f.hex() for f in frames), allow.hex(), str(len(rows)),
                *(x + " " + w for x, w in rows)]) + "\n")
            t = perf_counter()
            u = resource.getrusage(resource.RUSAGE_CHILDREN)
            r = subprocess.run([str(engine), str(inp), "6", str(len(rows)), str(out)],
                               capture_output=True, text=True, check=True)
            v = resource.getrusage(resource.RUSAGE_CHILDREN)
            timings[label] = dict(wall_seconds=perf_counter()-t,
                cpu_seconds=v.ru_utime+v.ru_stime-u.ru_utime-u.ru_stime,
                summary=r.stdout.strip())
            return [line.split() for line in out.read_text().splitlines()]

        source = Path(__file__).with_name("family_wave_body_splice.cpp")
        t = perf_counter()
        for name, flags in (("control", []), ("alt", ["-DSPLICE_ALTERNATES"]),
                            ("multi", ["-DSPLICE_MULTISOURCE"])):
            subprocess.run(["c++", "-O3", "-std=c++17", *flags, str(source),
                            "-o", str(tmp / name)], check=True)
        compile_seconds = perf_counter() - t
        control = run("control", originals, tmp / "control")
        require(not control, "single-scramble closure was not saturated")
        candidates = run("alternates", originals, tmp / "alt")
        extra, proofs = {}, {}
        for x, w, src, pos, width in candidates:
            w = w if w != "-" else ""
            verify(bytes.fromhex(x), w, originals[int(src)], int(pos), int(width))
            if w != known[x]:
                extra[x] = w
                proofs[x] = (w, originals[int(src)][0], originals[int(src)][1], pos, width)
        rows = originals + sorted(extra.items())
        additions = run("multi", rows, tmp / "multi")
        fresh = {}
        for x, w, src, pos, width in additions:
            w = w if w != "-" else ""
            require(x not in known and x not in fresh, "new key")
            verify(bytes.fromhex(x), w, rows[int(src)], int(pos), int(width))
            sx, sw = rows[int(src)]
            fresh[x] = (w, sx, sw, pos, width)
    write_rows(a.output / "alternates.tsv.gz", ("\t".join((x, *v)) for x, v in sorted(proofs.items())))
    write_rows(a.output / "added.tsv.gz", ("\t".join((x, *v)) for x, v in sorted(fresh.items())))
    t = perf_counter()
    can = Canonical()
    indexed = {bytes.fromhex(l) for l in unpack(a.snapshot / "local-indexed.tsv.gz").decode().splitlines()}
    bundle_raw = (a.snapshot / "local-bundle-manifest.json").read_bytes()
    require(sha(bundle_raw) == json.loads((a.snapshot / "local-snapshot.json").read_text())["bundle_sha256"],
            "bundle digest")
    bundle = {can.key(bytes(24) + bytes.fromhex(v["body"]))[0][24:]
              for v in json.loads(bundle_raw).values()}
    global_keys = set(json.loads(unpack(a.snapshot / "global-universe.json.gz"))["universe"])
    acts = [(itemgetter(*p), c + bytes(196)) for p, c in group_actions()]
    overlap = Counter()
    for x in fresh:
        state = bytes.fromhex(x)
        key, _ = can.key(state)
        hits = (key in indexed, key[24:] in bundle,
                sha(min(bytes(get(state)).translate(c) for get, c in acts)) in global_keys)
        for label, hit in zip(("indexed", "complete_body", "global_universe"), hits):
            overlap[label] += hit
        overlap["any"] += any(hits)
    overlap_seconds = perf_counter() - t
    result = dict(initial=len(known), alternate_scrambles=len(extra), control_new=len(control),
        additional=len(fresh), covered=len(known)+len(fresh), compile_seconds=compile_seconds,
        frozen_overlap=dict(overlap), fresh_against_frozen=len(fresh)-overlap["any"],
        overlap_seconds=overlap_seconds,
        timings=timings, total_wall_seconds=perf_counter()-start,
        alternates_sha256=sha(unpack(a.output / "alternates.tsv.gz")),
        added_sha256=sha(unpack(a.output / "added.tsv.gz")),
        scope="One frozen body; positive-only dual-model replay. No live/global overlap credit.")
    (a.output / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
