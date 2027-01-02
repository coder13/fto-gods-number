#!/usr/bin/env bash
# Small, offline checks of the stored evidence. The native searches and the
# label counts remain external, and must be rerun for an independent census.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -B - <<'PY'
import json
import os
from pathlib import Path
from subprocess import run, STDOUT
import sys
from tempfile import TemporaryDirectory
import re

data = Path("upper/results/mixed31")
with TemporaryDirectory() as temp:
    def output(*args, combine=False):
        return run(args, stdout=-1, stderr=STDOUT if combine else None, check=True).stdout

    def same(value, path):
        if value != path.read_bytes():
            raise SystemExit(f"mismatch in {path}")
        print(f"matched {path}", flush=True)

    for name, tool, log in [
        ("Mixed31", "mixed31_check", "mixed31-check"),
        ("ClippedSeven", "seven31", "seven-check"),
    ]:
        dest = Path(temp) / (name + ".lean")
        actual = output(sys.executable, "-B", "upper/"+tool+".py", "--lean", dest,
                        combine=name == "Mixed31")
        same(actual, data / (log+".log"))
        same(dest.read_bytes(), Path("lean/Fto") / dest.name)
    test = Path(temp) / "test"
    run([os.environ.get("CXX", "c++"), "-std=c++17", "-O2", "upper/finish31_test.cpp", "-o", test], check=True)
    same(output(test), data / "finish31-test.log")
    for profile, size in [("scores",833061864), ("partial",2758372024),
                          ("nine",29361628912), ("full",102847512048)]:
        plan = json.loads(output(sys.executable, "-B", "upper/h20031.py", profile, "--plan"))
        if plan["gpu_bytes"] != size:
            raise SystemExit(f"unexpected {profile} allocation {plan}")
        print(profile, size, "device bytes", flush=True)
    sparse = (data/"mixed31-sparse.log").read_text()
    if not ("all 100856640 nine 26656097 ten 390106 probes 27046203 mismatches 0" in sparse and
            "terminal 26624640 pullbacks 413581 bases 21299 peak 95 probes 27046203 mismatches 0" in sparse):
        raise SystemExit("CPU trial counts differ")
    for name, counts, size in [("sparsegpu", [0,0,0], 833061864),
                               ("compact", [0,0,0,2564160,353598,353598], 2758372024)]:
        gpu = (data/("mixed31-"+name+".log")).read_text()
        if ([int(x) for x in re.findall(r"cache queries (\d+) trials 9 ",gpu)] != counts or
                f"allocated {size} corners 26624640 mismatches 0" not in gpu.splitlines()):
            raise SystemExit("GPU trial counts differ")
    print("matched CPU and GPU trial summaries",flush=True)
PY
bash -n upper/run_seven31.sh
cd lean
LEAN_NUM_THREADS=${LEAN_NUM_THREADS:-4} lake build Fto.Mixed31 Fto.ClippedSeven Fto.SparseCorner31
