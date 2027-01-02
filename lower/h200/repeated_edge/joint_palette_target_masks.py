"""Compare baseline and joint necessary gates on a stratified frozen body panel."""
import argparse
import hashlib
import json
from random import Random
from pathlib import Path
from statistics import median
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import corner_edge_colour_pattern as cc
import edge_center_pattern as ec
from model import allow, corner_tree, group_actions, moves, require, frames, play
from global_checker_palette_masks import REGION


def digest(b):
    return hashlib.sha256(b).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--region", type=Path, default=REGION)
    p.add_argument("--stride", type=int, default=64)
    p.add_argument("--reference", type=Path, help="full-region budget-8 mask from global_checker_palette_masks.py")
    p.add_argument("--lookahead", action="store_true", help="also test one common move at budgets 7–9")
    p.add_argument("--fast-lookahead", action="store_true", help="test cached palette images for common-move checks")
    p.add_argument("--two-lookahead", action="store_true", help="test two shared moves on eight selected bodies")
    a = p.parse_args()
    if a.output.exists() or a.stride < 1:
        p.error("fresh output and positive stride required")
    t = time.perf_counter()
    m = json.loads((a.bundle/"manifest.json").read_text())
    require(m["format"] == "corner-palette-v1", "bundle")
    files = {n: (a.bundle/n).read_bytes() for n in m["sha256"]}
    require(all(digest(b) == m["sha256"][n] for n,b in files.items()), "bundle hashes")
    rm = json.loads((a.region/"manifest.json").read_text())
    raw = (a.region/"bodies.tsv").read_bytes()
    require(digest(raw) == rm["sha256"]["bodies.tsv"], "body hash")
    bodies = []
    for line in raw.decode().splitlines():
        i, b = line.split()
        body = bytes.fromhex(b)
        require(int(i) == len(bodies) and len(body) == 36, "body order")
        bodies.append(body)
    require(len(bodies) == 8192, "region")
    selected = list(range(0, len(bodies), a.stride))
    corners = sorted(corner_tree())
    require(files["corners.bin"] == b"".join(corners), "corner order")
    sites, colours = m["sites"], m["colours"]
    require(tuple(sites) == tuple(cc.AS), "sites")
    with tempfile.TemporaryDirectory(prefix="fto-joint-target-") as tmp:
        d = Path(tmp)
        def put(n, b):
            (d/n).write_bytes(b)
        put("moves", b"".join(moves))
        put("syms", b"".join(p+c for p,c in group_actions()[::36]))
        put("corners", b"".join(corners))
        put("sites", bytes(ec.SITES)+bytes(cc.AS))
        put("colours", bytes(ec.COLORS.index(i) if i in ec.COLORS else 255 for i in range(60)))
        put("allow", allow)
        put("starts", b"")
        put("joint-controls", b"")
        rng = Random(20270101)
        planted = bytearray()
        for k in (7,8,9):
            for j in range(64):
                s = play(frames[j % len(frames)], [rng.randrange(16) for _ in range(j % (k+1))])
                planted.extend(s + bytes([k]))
        put("lookahead-controls", planted)
        put("bodies", b"".join(bodies[i] for i in selected))
        two_ids = selected[::max(1,len(selected)//8)][:8]
        put("two-bodies", b"".join(bodies[i] for i in two_ids))
        reference_hash = None
        if a.reference:
            reference = a.reference.read_bytes()
            require(len(reference) == len(bodies)*1440, "reference dimensions")
            reference_hash = digest(reference)
            put("reference", b"".join(reference[i*1440:(i+1)*1440] for i in selected))
        for target, source in [
            ("joint-cs","corner-sym-u16le.bin"),("joint-side","side-corner-u16le.bin"),
            ("joint-dist","distance-u8.bin"),("joint-sp","palette-site-u8.bin"),
            ("joint-sc","palette-colour-u8.bin"),("joint-action","side-action-u8.bin")]:
            put(target, files[source])
        put("joint-sites", bytes(sites))
        put("joint-colours", bytes(colours.index(i) if i in colours else 255 for i in range(60)))
        for module in (ec, cc):
            exe, table = d/(module.__name__+"-build"), d/(module.__name__+"-table")
            subprocess.run(["c++","-O3","-std=c++17",str(Path(module.__file__).with_suffix(".cpp")),"-o",str(exe)],check=True)
            module.build(exe, table)
            table.rename(d/("edge_center_pattern.bin" if module is ec else "corner_edge_colour_pattern.bin"))
        exe = d/"bench"
        subprocess.run(["c++","-O3","-std=c++17",str(Path(__file__).with_suffix(".cpp")),"-o",str(exe)],check=True)
        setup = time.perf_counter()
        runs = json.loads(subprocess.check_output([str(exe),str(d)],text=True))
        timings = json.loads(subprocess.check_output([str(exe),str(d),"timing"],text=True))
        lookahead = None
        if a.lookahead:
            lookahead = json.loads(subprocess.check_output([str(exe),str(d),"look","check"],text=True))
        fast = None
        if a.fast_lookahead:
            fast_exe = d/"fast-look"
            subprocess.run(["c++","-O3","-std=c++17",str(Path(__file__).with_name("joint_palette_fast_look.cpp")),"-o",str(fast_exe)],check=True)
            fast = json.loads(subprocess.check_output([str(fast_exe),str(d)],text=True))
            if lookahead:
                fields = ("budget","baseline","joint","both","look_joint","look_both","child_checks")
                require(all(all(x[k] == y[k] for k in fields) for x,y in zip(fast["runs"],lookahead)), "fast lookahead equivalence")
        two = None
        if a.two_lookahead:
            two_exe = d/"two-look"
            subprocess.run(["c++","-O3","-std=c++17",str(Path(__file__).with_name("joint_palette_two_look.cpp")),"-o",str(two_exe)],check=True)
            two = json.loads(subprocess.check_output([str(two_exe),str(d)],text=True))
        if fast and two and two_ids == selected:
            require(all(x["budget"] == y["budget"] and x["baseline"] == y["baseline"] and
                        x["look_joint"] == y["one_joint"] and x["look_both"] == y["one_both"]
                        for x,y in zip(fast["runs"],two["runs"])), "one-step batch equivalence")
        if a.reference:
            reference_pass = int(subprocess.check_output([str(exe),str(d),"reference","check"],text=True))
            require(reference_pass == runs[0]["joint_only_pass"]+runs[0]["both_pass"], "reference mass")
    end = time.perf_counter()
    require(all(sum(r[k] for k in ("neither","joint_only_pass","baseline_only_pass","both_pass")) == len(selected)*11520 for r in runs), "mass")
    expected = [runs[0]["baseline_only_pass"]+runs[0]["both_pass"],
                runs[0]["joint_only_pass"]+runs[0]["both_pass"],
                runs[0]["both_pass"], runs[0]["both_pass"]]
    require(all(r["pass"] == expected[r["mode"]] for r in timings), "timed pass counts")
    if a.lookahead:
        require(isinstance(lookahead, list) and [r["budget"] for r in lookahead] == [7,8,9], "lookahead output")
        require(all(0 <= r["look_both"] <= r["both"] <= r["joint"] and
                    r["look_both"] <= r["look_joint"] <= r["joint"] for r in lookahead), "lookahead containment")
        require(lookahead[1]["joint"] == runs[0]["joint_only_pass"]+runs[0]["both_pass"] and
                lookahead[1]["both"] == runs[0]["both_pass"], "lookahead budget 8 mass")
    medians = {str(i): median(r["seconds"] for r in timings if r["mode"] == i) for i in range(4)}
    report = dict(scope="Necessary gates on frozen bodies at hypothetical remaining budgets; no solves or global coverage credited.",
                  region_sha256=digest(raw), reference_mask_sha256=reference_hash, bundle_manifest_sha256=digest((a.bundle/"manifest.json").read_bytes()),
                  selection="every stride-th body in frozen manifest order", stride=a.stride,
                  bodies=len(selected), positions=len(selected)*11520,
                  setup_seconds=setup-t, scan_seconds=end-setup, total_seconds=end-t, runs=runs,
                  timed_modes="0 baseline, 1 joint, 2 baseline then joint, 3 joint then baseline; budget 8",
                  timed_runs=timings, median_seconds=medians, lookahead=lookahead, fast_lookahead=fast, two_lookahead=two, two_body_indices=two_ids if a.two_lookahead else None,
                  planted_lookahead_controls=192 if a.lookahead else 0)
    a.output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))


if __name__ == "__main__":
    main()
