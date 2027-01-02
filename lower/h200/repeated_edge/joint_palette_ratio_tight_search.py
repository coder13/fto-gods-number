"""Compare weighted tight-move and static-ratio gates on the frozen 128-prefix holdout."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from model import corner_tree, frames, group_actions, moves, play, require, step
import corner_edge_colour_pattern as cc
import edge_center_pattern as ec
from random import Random
from extend23 import check

def digest(b):
    return sha256(b).hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("bundle", "ratio", "mask", "mask_report", "weighted_mask", "weighted_report", "output"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    require(not a.output.exists(), "fresh output required")
    started = time.perf_counter()
    manifest = json.loads((a.bundle/"manifest.json").read_text())
    files = {n:(a.bundle/n).read_bytes() for n in manifest["sha256"]}
    require(all(digest(b) == manifest["sha256"][n] for n,b in files.items()), "bundle")
    ratio = a.ratio.read_bytes()
    require(digest(ratio) == "4be1ffdcbac5174c7decef245558c8b1b4443130ceabdb271f139918139f2676", "ratio")
    raw = bytes.fromhex("".join((HERE/"joint-palette-ratio-holdout.hex").read_text().split()))
    require(digest(raw) == "4201c12785a21b3ba8e2e72df52d8a2362ea389994bc57a80f218a5844b31440"
            and len(raw) == 128*61, "frozen holdout")
    report = json.loads(a.mask_report.read_text())
    mask = a.mask.read_bytes()
    require(report["format"] == "canonical-descents-nonascending-u32le-v2"
            and digest(mask) == report["mask_sha256"]
            and digest(mask) == "cdc2c59098c0865aa456917529b788b14819fbb46b8b9b0afb8716b3ef6e8268", "mask")
    wm = a.weighted_mask.read_bytes()
    wr = json.loads(a.weighted_report.read_text())
    require(wr["format"] == "weighted-tight-near-u32le-v1"
            and wr["ratio_sha256"] == digest(ratio)
            and wr["bundle_manifest_sha256"] == digest((a.bundle/"manifest.json").read_bytes())
            and wr["mask_sha256"] == digest(wm)
            and digest(wm) == "37a7dafb6017178f7f8cce24d5db7cd41d66608eb66cc3568777546ec3b3e031", "weighted mask")
    def mapping(p):
        inv = bytes(p.index(i) for i in range(60))
        return bytes(moves.index(step(inv, step(v, p))) for v in moves)
    syms = [(p,c) for p,c in group_actions()
            if {p[i] for i in cc.AS} == set(cc.AS)
            and {c[i] for i in manifest["colours"]} == set(manifest["colours"])]
    require(report["bundle_manifest_sha256"] == digest((a.bundle/"manifest.json").read_bytes())
            and [bytes(row) for row in report["symmetry_move_images"]] ==
            [mapping(p) for p,c in syms], "symmetry convention")
    side = files["side-action-u8.bin"][:60]
    runs = []
    with tempfile.TemporaryDirectory(prefix="fto-ratio-mask-") as tmp:
        d = Path(tmp)
        def put(n,b):
            (d/n).write_bytes(b)
        corners = sorted(corner_tree())
        require(files["corners.bin"] == b"".join(corners), "corner order")
        for n,src in [("joint-cs","corner-sym-u16le.bin"), ("joint-side","side-corner-u16le.bin"),
                      ("joint-dist","distance-u8.bin"), ("joint-sp","palette-site-u8.bin"),
                      ("joint-sc","palette-colour-u8.bin"), ("joint-action","side-action-u8.bin")]:
            put(n,files[src])
        put("moves",b"".join(moves)); put("syms",b"".join(p+c for p,c in group_actions()[::36]))
        put("corners",b"".join(corners)); put("sites",bytes(ec.SITES)+bytes(cc.AS))
        put("colours",bytes(ec.COLORS.index(i) if i in ec.COLORS else 255 for i in range(60)))
        put("allow",__import__("model").allow); put("goals",b"".join(frames))
        put("joint-sites",bytes(manifest["sites"]))
        put("joint-colours",bytes(manifest["colours"].index(i) if i in manifest["colours"] else 255 for i in range(60)))
        put("ratio-descent",wm); put("weighted-R",ratio); put("starts",b""); put("joint-controls",b"")
        put("candidate11-starts",raw); put("descent",mask)
        put("gm",bytes(x for row in report["symmetry_move_images"] for x in row))
        put("sm",mapping(side))
        for mod in (ec,cc):
            builder,table = d/(mod.__name__+"-build"), d/(mod.__name__+"-table")
            subprocess.run(["c++","-O3","-std=c++17",str(Path(mod.__file__).with_suffix(".cpp")),
                            "-o",str(builder)], check=True)
            mod.build(builder,table)
            table.rename(d/("edge_center_pattern.bin" if mod is ec else "corner_edge_colour_pattern.bin"))
        hashes = {p.name:digest(p.read_bytes()) for p in d.iterdir() if p.is_file()}
        require(hashes["joint-dist"] == "286ddbc0079195eefc408a53684b452e27c56cbef0eb903e564944a137b9689b", "joint table")
        exe = d/"search"
        subprocess.run(["c++", "-O3", "-std=c++17",
                        str(HERE/"joint_palette_ratio_tight_search.cpp"), "-o", str(exe)], check=True)
        prepared = time.perf_counter()
        runs = json.loads(subprocess.check_output([str(exe), str(d), "1000000"], text=True))
        # Separate planted positive controls, excluded from timing and yield.
        rng = Random(149)
        controls = [play(frames[0], [rng.randrange(16) for _ in range(1+i%4)])
                    for i in range(16)]
        (d/"candidate11-starts").write_bytes(b"".join(s+bytes([16]) for s in controls))
        control_runs = json.loads(subprocess.check_output(
            [str(exe), str(d), "1000000", "4"], text=True))
    searched = time.perf_counter()
    ref = runs[0]["cases"]
    for run in runs:
        require(len(run["cases"]) == 128, "case count")
        for i, (status, tail, _) in enumerate(run["cases"]):
            if ref[i][0] != 2 and status != 2:
                require([status, tail] == ref[i][:2], "outcome mismatch")
            if status == 1:
                check(raw[61*i:61*i+60], [int(c, 16) for c in tail], limit=12)
    for run in control_runs:
        require(all(row[0] == 1 for row in run["cases"]), "planted controls")
        for s, (_, tail, _) in zip(controls, run["cases"]):
            check(s, [int(c, 16) for c in tail], limit=4)
    result = dict(planted_controls=len(controls), scope="128 frozen fixed-prefix CPU subproblems; mode 0 static ratio plus ordinary mask, "
                  "1 weighted mask then ordinary mask, 2 ordinary then weighted mask. "
                  "No global coverage or GPU throughput credit.",
                  baseline_sha256=hashes, holdout_sha256=digest(raw), mask_sha256=digest(mask), weighted_mask_sha256=digest(wm),
                  prepare_seconds=prepared-started, search_seconds=searched-prepared,
                  replay_seconds=time.perf_counter()-searched,
                  median_seconds={str(m):median(r["seconds"] for r in runs if r["mode"]==m)
                                  for m in range(3)}, runs=runs)
    a.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result["median_seconds"]))
    for r in runs:
        print({k:v for k,v in r.items() if k != "cases"})

if __name__ == "__main__":
    main()
