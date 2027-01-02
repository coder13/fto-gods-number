"""Pilot center-color corrections fixing edges, permitting corner movement."""
import argparse
from collections import Counter
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import time

from family_wave_mixed_incidence_verify import AS, BS
from global_checker_center_kernel import word
from model import allow, moves, play, require, solved, undo

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--depth", type=int, choices=(5, 6), required=True)
    ap.add_argument("--include-66", action="store_true", help="include all 6+6 joins")
    ap.add_argument("--sample-66", type=int, default=0,
                    help="include 6+6 edge buckets with hash divisible by this stride")
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--bank", type=Path, required=True)
    a = ap.parse_args()
    require(not (a.include_66 and a.sample_66) and a.sample_66 >= 0
            and (a.depth == 6 or not (a.include_66 or a.sample_66)), "sampling options")
    require(not a.output.exists() and not a.bank.exists(), "fresh output")
    start = time.perf_counter()
    parts = (tuple(range(24, 36)), tuple(AS), tuple(BS))
    labels = [sorted({solved[i] for i in p}) for p in (AS, BS)]
    require(all(len(x) == 4 for x in labels), "palettes")
    codes = [sum(labels[j].index(solved[i]) << (4*k) for k, i in enumerate(p))
             for j, p in enumerate((AS, BS))]
    transforms = [[sum(p.index(m[i]) << (4*k) for k, i in enumerate(p))
                   for m in moves] for p in parts]
    inp = "\n".join(map(str, [a.depth, *codes, *(x for row in transforms for x in row),
                              *allow, 1 if a.include_66 else a.sample_66]))
    with tempfile.TemporaryDirectory(prefix="fto-edge-fibre-") as tmp:
        exe = Path(tmp) / "scan"
        subprocess.run(["c++", "-O3", "-std=c++17", str(HERE / "global_checker_edge_fibre.cpp"),
                        "-o", str(exe)], check=True)
        result = json.loads(subprocess.check_output([exe, a.bank.resolve()], input=inp, text=True))
    checks = 0
    if not result["aborted"]:
        seen = set()
        hist = Counter()
        with a.bank.open("rb") as f:
            while row := f.read(18):
                require(len(row) == 18, "record")
                key, u, v, du, dv = struct.unpack("<QIIBB", row)
                w = word(u, du) + undo(word(v, dv))
                if not (a.include_66 or a.sample_66) or checks % 4096 == 0:
                    s = play(solved, w)
                    actual = sum(labels[j].index(s[i]) << (2*(12*j+k))
                                 for j, p in enumerate((AS, BS)) for k, i in enumerate(p))
                    require(s[24:36] == solved[24:36] and actual == key, "edge fibre replay")
                require(len(w) <= 2*a.depth, "length")
                hist[len(w)] += 1
                checks += 1
        require(checks == result["distinct"] and
                [hist[i] for i in range(2*a.depth+1)] == result["hist"], "histogram")
    result.update(native_projection_replays=checks,
                  python_replays=(checks if not (a.include_66 or a.sample_66) else (checks+4095)//4096), seconds=round(time.perf_counter()-start, 3),
                  scope="Constructive fixed-edge center-color bank from equal-edge half joins; "
                        "corners are unconstrained. " +
                        ("Includes all 6+6 joins. " if a.include_66 else
                         f"Samples 6+6 buckets at stride {a.sample_66}. " if a.sample_66 else
                         "Omits 6+6 joins. ") +
                        "No exhaustive full-state or symmetry count.")
    a.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
