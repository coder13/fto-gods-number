"""Check the compact corner union against the frozen full-site union."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import struct
import gzip
import tempfile
import time

from global_checker_center_kernel import word
from model import play, require, solved, undo

HERE = Path(__file__).resolve().parent


def digest(path):
    h = sha256()
    with path.open("rb") as f:
        while block := f.read(1024*1024):
            h.update(block)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--centers", type=Path, required=True)
    ap.add_argument("--fibre", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    require(not a.output.exists(), "fresh output")
    with tempfile.TemporaryDirectory(prefix="fto-codec-bench-") as tmp:
        d = Path(tmp)
        start = time.perf_counter()
        subprocess.run(["python3", "-B", str(HERE/"global_checker_corner_codec.py"),
                        "--output", str(d/"codec"), "--report", str(d/"report")],
                       check=True, stdout=subprocess.DEVNULL)
        build = time.perf_counter()-start
        subprocess.run(["c++", "-O3", "-std=c++17",
                        str(HERE/"global_checker_corner_codec_union.cpp"), "-o", str(d/"union")],
                       check=True)
        # Synthetic shared-center labels exercise multiple actions and repeated
        # rows. This checks the algebra; relabelled rows are not certificates.
        with a.fibre.open("rb") as f:
            raw = [f.read(18) for _ in range(128)]
        require(all(len(r) == 18 for r in raw), "control rows")
        groups = []
        for i, row in enumerate(raw):
            groups.append(struct.pack("<Q", i//4) + row[8:])
        groups += groups[:8]
        (d/"b").write_bytes(b"".join(groups))
        (d/"a").write_bytes(b"".join(struct.pack("<QB", i, 10) for i in range(32)))
        control = json.loads(subprocess.check_output(
            [d/"union", d/"codec", d/"a", d/"b"], text=True))
        bank = json.loads(gzip.decompress(
            (HERE/"results/nested-factors-v1/banks-ab.json.gz").read_bytes()))
        corners = [(bytes.fromhex(r["state"])[:24], len(r["scramble"]))
                   for r in bank["corner"]]
        outcomes = {}
        def offer(key, state, cost):
            if cost <= 23:
                outcomes[key, state] = min(outcomes.get((key, state), 99), cost)
        for i in range(32):
            for c, k in corners:
                offer(i, c, 10+k)
        for row in groups:
            key, u, v, du, dv = struct.unpack("<QIIBB", row)
            w = word(u, du) + undo(word(v, dv))
            for c, k in corners:
                offer(key, play(c+solved[24:], w)[:24], du+dv+k)
        hist = [0]*24
        for cost in outcomes.values():
            hist[cost] += 1
        require(hist == control["joint_cost_hist"], "multi-action physical control")
        start = time.perf_counter()
        result = json.loads(subprocess.check_output(
            [d/"union", d/"codec", a.centers, a.fibre], text=True))
        elapsed = time.perf_counter()-start
        reference = json.loads((HERE/"results/edge-fibre-v1/joint-union.json").read_text())
        require(result["joint_cost_hist"] == reference["joint_cost_hist"] and
                result["shared_a_centers"] == reference["shared_centers"],
                "full-site reference mismatch")
        codec = json.loads((d/"report").read_text())
    out = dict(codec=codec, union=result, reference_match=True,
               synthetic_multi_action_controls=len(groups), multi_action_control_match=True,
               codec_build_seconds=round(build, 3), union_seconds=round(elapsed, 3),
               input_sha256={"centers": digest(a.centers), "fibre": digest(a.fibre)},
               scope="Compact codec reproduces the selected single-B union. The codec also "
                     "accepts multiple B rows per center and keeps minimum cost per corner "
                     "action. No complete multi-action enumeration is claimed.")
    a.output.write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k:v for k,v in out.items() if k not in ("codec", "union")}, indent=2))


if __name__ == "__main__":
    main()
