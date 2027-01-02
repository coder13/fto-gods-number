"""Build and verify packed Lean certificates for aligned checkerboard receipts.

Each lane retains its original zero-based receipt index. The manifest is an
external provenance map; the Lean theorems certify the decoded scrambles and
their B-only continuations. This does not establish a global partition.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time

from global_checker_batch_generate import groups, lean_batch, require


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def block_source(modules):
    lines = ["import Fto.Lower.GlobalCheckerOrbit"]
    lines.extend("import " + m["module"] for m in modules)
    lines.extend(["namespace PackedBlocks",
                  "open Fto Fto.Algebra Fto.Lower.GlobalCheckerOrbit "
                  "Fto.Lower.FamilyWaveOffsets"])
    for m in modules:
        name, n, r = m["module"], m["lanes"], m["r"]
        ns = "Packed" + name
        lines.append(f"theorem block{name[19:]} (i : Fin {n}) {{x : State}} "
                     f"(hx : block (run (Fto.Orbit.frame {r}) (decode i.val {ns}.u)) x) "
                     f": within x 23 := coverBlock ({ns}.covered i) hx")
    lines.append("end PackedBlocks")
    return "\n".join(lines) + "\n"


def build(receipts, paths, out):
    require(not out.exists(), "output directory must be new")
    batches = groups(receipts, paths, indexed=True)
    out.mkdir(parents=True)
    modules = []
    seen = set()
    with (out / "lanes.tsv").open("w") as lanes:
        lanes.write("module\tlane\treceipt_index\n")
        for (r, s, d), rows in batches:
            # Keep individual kernel checks bounded even for other inputs.
            for start in range(0, len(rows), 1024):
                chunk = rows[start:start+1024]
                name = f"GlobalCheckerPacked{len(modules):03d}"
                source = out / (name + ".lean")
                source.write_text(lean_batch(r, s, d, [(u, v) for _, u, v in chunk],
                                             "Packed" + name))
                for lane, (index, _, _) in enumerate(chunk):
                    require(index not in seen, "duplicate receipt")
                    seen.add(index)
                    lanes.write(f"{name}\t{lane}\t{index}\n")
                modules.append({"module": name, "lanes": len(chunk),
                                "r": r, "s": s, "route": list(d),
                                "sha256": digest(source)})
    require(seen == set(range(len(seen))), "missing receipt index")
    root = out / "GlobalCheckerPackedAll.lean"
    root.write_text("".join(f"import {m['module']}\n" for m in modules))
    blocks = out / "GlobalCheckerPackedBlocks.lean"
    blocks.write_text(block_source(modules))
    manifest = {"format": 2, "receipts_sha256": digest(receipts),
                "paths_sha256": digest(paths), "lanes_sha256": digest(out / "lanes.tsv"),
                "root_sha256": digest(root), "blocks_sha256": digest(blocks),
                "rows": len(seen), "modules": modules}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def verify(out, lean, lib, timeout):
    manifest = json.loads((out / "manifest.json").read_text())
    require(manifest["format"] == 2, "manifest format")
    require(digest(out / "lanes.tsv") == manifest["lanes_sha256"], "lane digest")
    require(digest(out / "GlobalCheckerPackedAll.lean") == manifest["root_sha256"],
            "root digest")
    modules = manifest["modules"]
    blocks = out / "GlobalCheckerPackedBlocks.lean"
    require(digest(blocks) == manifest["blocks_sha256"] and
            blocks.read_text() == block_source(modules), "block adapter source")
    names = [m["module"] for m in modules]
    require(names == [f"GlobalCheckerPacked{i:03d}" for i in range(len(names))],
            "module sequence")
    require((out / "GlobalCheckerPackedAll.lean").read_text() ==
            "".join(f"import {name}\n" for name in names), "root imports")
    counts = {m["module"]: m["lanes"] for m in modules}
    lanes = {name: set() for name in names}
    indices = set()
    with (out / "lanes.tsv").open() as f:
        require(f.readline().rstrip("\n") == "module\tlane\treceipt_index", "lane header")
        for line in f:
            name, lane, index = line.split()
            lane, index = int(lane), int(index)
            require(name in lanes and 0 <= lane < counts[name] and
                    lane not in lanes[name] and index not in indices, "duplicate or invalid lane")
            lanes[name].add(lane)
            indices.add(index)
    require(indices == set(range(manifest["rows"])) and
            all(len(lanes[name]) == counts[name] for name in names), "lane coverage")
    env = os.environ.copy()
    env["LEAN_PATH"] = os.pathsep.join((str(out.resolve()), str(lib.resolve()),
                                       env.get("LEAN_PATH", "")))
    results = []
    start = time.monotonic()
    for m in modules:
        name = m["module"]
        require(name.startswith("GlobalCheckerPacked") and name[19:].isdigit(),
                "module name")
        require(digest(out / (name + ".lean")) == m["sha256"], "source digest")
        t = time.monotonic()
        p = subprocess.run([str(lean), "-o", name + ".olean", name + ".lean"],
                           cwd=out, env=env, capture_output=True, text=True,
                           timeout=timeout)
        require(p.returncode == 0, f"{name}: {p.stdout}{p.stderr}")
        results.append({"module": name, "seconds": round(time.monotonic()-t, 3)})
    t = time.monotonic()
    p = subprocess.run([str(lean), "GlobalCheckerPackedAll.lean"], cwd=out,
                       env=env, capture_output=True, text=True, timeout=timeout)
    require(p.returncode == 0, f"aggregate: {p.stdout}{p.stderr}")
    aggregate_seconds = round(time.monotonic()-t, 3)
    t = time.monotonic()
    p = subprocess.run([str(lean), "GlobalCheckerPackedBlocks.lean"], cwd=out,
                       env=env, capture_output=True, text=True, timeout=timeout)
    require(p.returncode == 0, f"block adapter: {p.stdout}{p.stderr}")
    block_seconds = round(time.monotonic()-t, 3)
    rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    report = {"rows": manifest["rows"], "modules": len(results),
              "seconds": round(time.monotonic()-start, 3),
              "aggregate_seconds": aggregate_seconds, "block_adapter_seconds": block_seconds,
              "child_maxrss_bytes": rss if sys.platform == "darwin" else rss * 1024,
              "manifest_sha256": digest(out / "manifest.json"), "results": results}
    (out / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def audit(receipts, paths, out):
    """Reconstruct the packed source and lane map from the original inputs."""
    with tempfile.TemporaryDirectory(prefix="fto-packed-audit-") as tmp:
        rebuilt = Path(tmp) / "rebuilt"
        build(receipts, paths, rebuilt)
        manifest = json.loads((rebuilt / "manifest.json").read_text())
        files = ["manifest.json", "lanes.tsv", "GlobalCheckerPackedAll.lean",
                 "GlobalCheckerPackedBlocks.lean"]
        files.extend(m["module"] + ".lean" for m in manifest["modules"])
        for name in files:
            require(digest(rebuilt / name) == digest(out / name), f"rebuild mismatch: {name}")
    return manifest


def main():
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest="command", required=True)
    b = subs.add_parser("build")
    b.add_argument("receipts", type=Path)
    b.add_argument("paths", type=Path)
    b.add_argument("out", type=Path)
    v = subs.add_parser("verify")
    v.add_argument("out", type=Path)
    v.add_argument("--lean", type=Path, required=True)
    v.add_argument("--lib", type=Path, required=True)
    v.add_argument("--timeout", type=int, default=90)
    a = subs.add_parser("audit")
    a.add_argument("receipts", type=Path)
    a.add_argument("paths", type=Path)
    a.add_argument("out", type=Path)
    a = parser.parse_args()
    if a.command == "build":
        m = build(a.receipts, a.paths, a.out)
        print(f"{m['rows']} lanes, {len(m['modules'])} modules")
    elif a.command == "verify":
        r = verify(a.out.resolve(), a.lean.resolve(), a.lib, a.timeout)
        print({k: v for k, v in r.items() if k != "results"})
    else:
        m = audit(a.receipts, a.paths, a.out)
        print(f"reconstructed {m['rows']} lanes in {len(m['modules'])} modules")


if __name__ == "__main__":
    main()
