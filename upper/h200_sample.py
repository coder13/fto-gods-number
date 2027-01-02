"""Price the short-family pass on a 24-block holdout from the first 417 blocks.

Extract the sample kit under <benchmark workspace>/pilot after running the
comparison benchmark. From that workspace run python3 -Bu pilot/upper/h200_sample.py.
The run needs the compiled wide/q16. Only the generated sample/ directory is new.
"""
import concurrent.futures as cf
import hashlib
import os
from pathlib import Path
import shutil
import subprocess as sp
import time

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ROOT = PILOT.parent
BIN = PILOT / "bin"
DATA = PILOT / "data/upper"
DB = "open-orbit9-repeat-away-counts16-96.bin"
SAMPLE = [round((i + .5) * 417 / 24 - .5) for i in range(24)]
THREADS = len(os.sched_getaffinity(0))
SIEVE = ROOT / "wide/q16"


def build():
    if all((BIN / f).is_file() for f in ("uniform", "find-routes", "route-audit")):
        return
    BIN.mkdir()
    start = time.monotonic()
    deps = ROOT / "orbit16/build/release/deps"
    rlib, = deps.glob("libomelettehedron-*.rlib")
    os.environ.update(CARGO_HOME=str(ROOT / "cargo"), RUSTUP_HOME=str(ROOT / "rustup"),
                      PATH=f"{ROOT}/cargo/bin:/usr/local/cuda/bin:" + os.environ["PATH"])
    if (ROOT / "dependencies").is_dir():
        os.environ["CARGO_NET_OFFLINE"] = "true"
    sp.run(["cargo", "build", "--locked", "--release", "--quiet", "--manifest-path",
            HERE / "Cargo.toml", "--target-dir", PILOT / "build", "--bin", "uniform"],
           check=True, cwd=ROOT)
    shutil.copy(PILOT / "build/release/uniform", BIN / "uniform")
    sp.run(["rustc", "--edition=2021", "-O", HERE / "route_audit.rs", "-o", BIN / "route-audit"], check=True)
    sp.run(["rustc", "--edition=2021", "-O", "-C", "lto=fat", "-C", "panic=abort",
            "-C", "codegen-units=1", "-L", f"dependency={deps}", "--extern", f"omelettehedron={rlib}",
            HERE / "find_routes.rs", "-o", BIN / "find-routes"], check=True)
    print("build_seconds", round(time.monotonic() - start, 3))


def trial():
    os.chdir(DATA)
    for name in ("anchors.bin", DB):
        if not Path(name).exists():
            Path(name).symlink_to(ROOT / "data/upper" / name)
    Path("sample").mkdir()
    ledger = {line.split()[0]: line.split()[1:]
              for line in (HERE / "results/routes417.txt").read_text().splitlines()}
    print("blocks", SAMPLE, "threads", THREADS)
    print("slots", 32768 * len(SAMPLE), "routes", sum(int(ledger[f"r{i}"][3]) for i in SAMPLE))
    os.environ["OMP_NUM_THREADS"] = str(THREADS)
    os.environ["RAYON_NUM_THREADS"] = "1"

    def run(stage, i):
        ref, name = f"uniform-runs/r{i}", f"sample/r{i}"
        uniform = [BIN / "uniform", "--db", DB]
        cmd = {
            "plan": uniform + ["--plans", name+".plans", "--slots", ref+".slots"],
            "sieve": [SIEVE, name+".plans", "fast"],
            "capture": [SIEVE, name+".plans", "capture", name+".fast", "10000", name+".pairs"],
            "refine": uniform + ["--pairs", name+".pairs"],
        }[stage]
        start = time.monotonic()
        result = sp.run(cmd, capture_output=True, timeout=180)
        elapsed = time.monotonic() - start
        if result.returncode:
            raise RuntimeError((stage, i, result.stderr[-500:]))
        if stage == "plan":
            assert hashlib.sha256(Path(name+".plans").read_bytes()).hexdigest() == ledger[f"r{i}"][0]
        elif stage == "capture":
            assert Path(name+".pairs").read_bytes() == Path(ref+".pairs").read_bytes(), i
        else:
            ext = ".fast" if stage == "sieve" else ".refined"
            assert result.stdout == Path(ref+ext).read_bytes(), i
            Path(name+ext).write_bytes(result.stdout)
        return i, round(elapsed, 4)

    t0 = time.monotonic()
    for phase in ["plan", "sieve", "capture", "refine"]:
        t = time.monotonic()
        workers = THREADS if phase in ("plan", "refine") else 1
        with cf.ThreadPoolExecutor(max_workers=workers) as pool:
            for block, duration in pool.map(lambda i: run(phase, i), SAMPLE):
                print("match", phase, block, duration)
        print("stage_seconds", phase, round(time.monotonic() - t, 3))
    pairs = [f"sample/r{i}.{ext}" for i in SAMPLE for ext in ("plans", "routes")]
    for phase, cmd in [("routes", [BIN / "find-routes", str(THREADS)]),
                       ("audit", [BIN / "route-audit"])]:
        t = time.monotonic()
        sp.run(cmd + pairs, check=True, timeout=180)
        print("stage_seconds", phase, round(time.monotonic() - t, 3))
    for i in SAMPLE:
        rows = Path(f"sample/r{i}.routes").read_bytes()
        expected = ledger[f"r{i}"]
        assert hashlib.sha256(rows).hexdigest() == expected[1]
        assert len(rows) == int(expected[3]) * 5
    print("reference_open_slots", sum(len(Path(f"uniform-runs/r{i}.open").read_text().splitlines()) for i in SAMPLE))
    print("matched_all", len(SAMPLE), "total_seconds", round(time.monotonic() - t0, 3))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    build()
    trial()
