"""Once setup_h200.sh has staged an 'all' run, run here on the H200.

python3 -u upper/h200_bench.py build    # separate scratch sources and binaries
python3 -u upper/h200_bench.py orbit    # compare to a verified stock run
python3 -u upper/h200_bench.py sieve    # warmed, balanced trials
python3 -u upper/h200_bench.py controls # corruption tests using anonymous memory
python3 -u upper/h200_bench.py wide     # standalone on a fresh workspace

Use the directory printed as 'Remote workspace'. The original sources, the
stock verifier and all reference artifacts are left intact. The comparison
run must reproduce the stock target and witness files byte for byte.
"""

import argparse
import concurrent.futures
import csv
import hashlib
import os
from pathlib import Path
import re
import resource
import shutil
import statistics
import struct
import subprocess as sp
import time

ROOT = Path.cwd()
SRC = ROOT / "upper"
DATA = ROOT / "data/upper"
STOCK = ROOT / "orbit16"
FAST = ROOT / "wide"
CODE = FAST / "src"
CORES = len(os.sched_getaffinity(0))
os.environ.update(CARGO_HOME=str(ROOT / "cargo"), RUSTUP_HOME=str(ROOT / "rustup"),
                  CUDA_CACHE_PATH=str(ROOT / "cuda-cache"),
                  PATH=f"{ROOT}/cargo/bin:/usr/local/cuda/bin:" + os.environ["PATH"],
                  OMP_NUM_THREADS=str(CORES))
if (ROOT / "dependencies").is_dir():
    os.environ["CARGO_NET_OFFLINE"] = "true"


def edit(name, *pairs):
    """Change only the scratch copy, requiring each original fragment once."""
    text = (SRC / name).read_text()
    for old, new in pairs:
        if text.count(old) != 1:
            raise ValueError(f"Review {name} before applying the benchmark change {old!r}")
        text = text.replace(old, new)
    (CODE / name).write_text(text)


def parallel_replay():
    # Reuse the original physical endpoint test and per-row assertions. Keep
    # the original CLI, header and EOF checks. Partition only complete rows.
    src = (SRC / "replay_orbit.rs").read_text()
    begin = src.index("    let mut count = 0u64;\n    for key in 0..rows {")
    body = src[src.index("        let len = u32le();", begin):
               src.index("        count += len as u64;", begin)]
    rest = src[src.index("    if !test {", begin):]
    if "verifier.valid(" not in body or "last < Some(score)" not in body:
        raise ValueError("Review the witness verifier before benchmarking")
    code = src[:begin] + r"""
    use rayon::prelude::*;
    assert!(!test && rows == N);  // Only accept complete certificates.
    let threads = std::thread::available_parallelism().unwrap().get();
    let pool = rayon::ThreadPoolBuilder::new().num_threads(threads).build().unwrap();
    let mut data = Vec::new();
    stream.read_to_end(&mut data).unwrap();
    let mut bounds = Vec::with_capacity(rows+1);
    let mut off = 0usize;
    bounds.push(off);
    for _ in 0..rows {
        let n = u32::from_le_bytes(data[off..off+4].try_into().unwrap()) as usize;
        assert!(n <= 96);
        off += 4 + 12*n;
        assert!(off <= data.len());
        bounds.push(off);
    }
    assert_eq!(off, data.len());
    eprintln!("parallel replay threads {} rows {} bytes {}", threads, rows, off);
    let count: u64 = pool.install(|| (0..rows).into_par_iter().with_min_len(256).map(|key| {
        let mut row = &data[bounds[key]..bounds[key+1]];
        let mut u32le = || {
            let mut buf = [0; 4];
            row.read_exact(&mut buf).unwrap();
            u32::from_le_bytes(buf)
        };
""" + body + r"""
        assert!(row.is_empty());
        len as u64
    }).sum());
""" + rest
    (CODE / "replay_orbit.rs").write_text(code)


def build(standalone=False):
    started = time.monotonic()
    CODE.mkdir(parents=True)
    for name in ["Cargo.toml", "Cargo.lock"]:
        shutil.copyfile(SRC / name, CODE / name)
    for header in SRC.glob("*.cuh"):
        shutil.copyfile(header, CODE / header.name)
    parallel_replay()
    # Each seed still takes the same path and all concurrent updates are
    # integer minima. Allow an entire depth-16 frontier per launch.
    edit("long.cu", ("top == 14 ? 65536 : 32768;", "top == 14 ? 65536 : 2097152;"))
    edit("return_kernels.cuh", ("batch = 65536;", "batch = 1048576;"),
         ("batch = 2048;", "batch = 32768;"))
    nvcc = ["nvcc", "-std=c++17", "-arch=sm_90", "-O3"]
    defs = ["-DMULTI=96", "-DRETURNS=2", "-DREPEAT", "-DORBIT_LEN=9",
            "-DOPEN_JUMP", "-DKEEP_PARTIAL"]
    cmds = [nvcc + defs + ["-D" + name, CODE / "long.cu", "-o", FAST / name]
            for name in ("TRACE_SCORES", "RECOVER_WORDS")]
    cmds += [["cargo", "build", "--quiet", "--locked", "--release", "--bin", "replay-orbit",
              "--manifest-path", CODE / "Cargo.toml", "--target-dir", FAST / "build"]]
    variants = ["long.cu", "return_kernels.cuh", "replay_orbit.rs"]
    if standalone:
        cmds.append(nvcc + [SRC / "check_orbit.cu", "-o", FAST / "check_orbit"])
    else:
        # 30 independent mask columns, each written by exactly one worker.
        loop = "        for (U b = 0; b < K / 32; ++b) {\n            std::vector<Gather> cols;"
        edit("uniform_gpu.cu", (loop, "#pragma omp parallel for schedule(static)\n" + loop),
             ("constexpr U batch = 4096;", "constexpr U batch = 32768;"))
        variants.append("uniform_gpu.cu")
        for tile in (16, 64):
            cmds.append(nvcc + ["-Xcompiler=-fopenmp", f"-DSLOT_TILE={tile}",
                                CODE / "uniform_gpu.cu", "-o", FAST / f"q{tile}"])
        (FAST / "check_orbit").symlink_to(STOCK / "check_orbit")
    for name in variants:
        print("variant", hashlib.sha256((CODE / name).read_bytes()).hexdigest(), name)
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(cmds)) as pool:
        for result in pool.map(sp.check_call, cmds):
            assert result == 0
    (FAST / "replay-orbit").symlink_to(FAST / "build/release/replay-orbit")
    print("parallel_build_seconds", round(time.monotonic() - started, 3))


def orbit(standalone=False):
    if not standalone and "verified depth 16\n" not in (STOCK / "run.log").read_text():
        raise ValueError("Complete the standard depth-16 run first")
    sp.run(["sha256sum", "-c", SRC / "results/orbit16.sha256"], cwd=DATA, check=True)
    start = time.monotonic()
    command = ["python3", "-B", SRC / "orbit_replay.py", "--source", DATA,
               "--output", "trace16", "--top", "16"]
    with sp.Popen(command, cwd=FAST) as proc, (FAST / "usage.csv").open("w") as log:
        rows = csv.writer(log)
        rows.writerow(["elapsed_s", "stage", "threads", "cpu_cores", "rss_mib",
                       "gpu_pct", "memory_busy_pct", "vram_mib", "watts", "sm_mhz"])
        previous = {}
        while proc.poll() is None:
            try:
                proc.wait(timeout=1)
            except sp.TimeoutExpired:
                snapshot(proc.pid, rows, start, previous)
                log.flush()
        if proc.returncode:
            raise sp.CalledProcessError(proc.returncode, command)
    print("wide_wall_seconds", round(time.monotonic() - start, 3))
    if standalone:
        sp.run(["sha256sum", "-c", SRC / "results/h200-output.sha256"],
               cwd=FAST / "trace16", check=True)
        return
    for name in ["targets.bin", "words.bin"]:
        sp.run(["cmp", STOCK / "trace16" / name, FAST / "trace16" / name], check=True)
        print("identical", name)


def snapshot(pid, rows, start, previous):
    """Sample only the active verifier/search child and device-wide counters."""
    children = Path(f"/proc/{pid}/task/{pid}/children")
    try:
        child = children.read_text().split()
        if not child:
            return
        info = Path(f"/proc/{int(child[0])}/stat").read_text().split()
    except (FileNotFoundError, ProcessLookupError):
        return
    now = time.monotonic()
    used = (int(info[13]) + int(info[14])) / os.sysconf("SC_CLK_TCK")
    then, old = previous.get(info[0], (now, 0))
    cpu = round((used - old) / (now - then), 2) if now > then else ""
    previous[info[0]] = now, used
    counters = "utilization.gpu,utilization.memory,memory.used,power.draw,clocks.sm"
    raw = sp.check_output(["nvidia-smi", "--query-gpu=" + counters,
                           "--format=csv,noheader,nounits", "-i", "0"], text=True)
    rss = int(info[23]) * os.sysconf("SC_PAGESIZE") // 2**20
    rows.writerow([round(now - start, 3), info[1].strip("()"), info[19], cpu, rss,
                   *raw.strip().replace(" ", "").split(",")])


def controls():
    """Both programs must reject a bad endpoint and a truncated final record."""
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    source = STOCK / "trace16/words.bin"
    # Only the anonymous RAM copy is ever changed.
    with os.fdopen(os.memfd_create("negative-controls"), "w+b") as f:
        with source.open("rb") as good:
            shutil.copyfileobj(good, f, 4 << 20)
        assert f.tell() == source.stat().st_size
        f.seek(16)
        while struct.unpack("<I", f.read(4))[0] == 0:
            pass
        offset = f.tell()
        original = f.read(4)
        f.seek(offset)
        # Keep a legal length, but use an impossible relative corner / edge index.
        f.write(struct.pack("<I", struct.unpack("<I", original)[0] | 0xfffff))
        for case in ("bad_index", "truncated"):
            if case == "truncated":
                f.seek(offset)
                f.write(original)
                f.truncate(source.stat().st_size - 1)
            for root in (STOCK, FAST):
                f.seek(0)
                result = sp.run([root / "replay-orbit", "--depth", "16", "-"],
                                stdin=f, capture_output=True, timeout=420)
                if result.returncode == 0 or b"panicked at" not in result.stderr:
                    raise ValueError(f"Unexpected response from {root.name} on {case}")
                print("rejected", root.name, case, result.stderr.decode().split("panicked at")[-1].splitlines()[1])


def sieve():
    folder = DATA / "uniform-runs"
    blocks = [220, 280, 350]
    modes = [ROOT / "q8", FAST / "q16", FAST / "q64"]
    times = {exe: [] for exe in modes}
    for trial in range(-1, 3):
        # Rotate block order and variant order, with one excluded warmup per binary.
        for i in range(1 if trial < 0 else len(blocks)):
            block = blocks[(i + max(trial, 0)) % len(blocks)]
            expected = (folder / f"r{block}.fast").read_bytes()
            for j in range(len(modes)):
                exe = modes[(j + i + trial) % len(modes)]
                start = time.monotonic()
                result = sp.run([exe, folder / f"r{block}.plans", "fast"],
                                capture_output=True, check=True)
                wall = time.monotonic() - start
                if result.stdout != expected:
                    raise ValueError(f"{exe} block {block} mismatch")
                inner = float(re.search(rb"32768 slots in ([0-9.]+) seconds", result.stderr)[1])
                print("sample", trial, block, exe.name, inner, round(wall, 6))
                if trial >= 0:
                    times[exe].append((inner, wall))
    for exe, pairs in times.items():
        inside, wall = zip(*pairs)
        print("matched", exe.name, "blocks", len(pairs),
              "median_inner", round(statistics.median(inside), 6),
              "median_wall", round(statistics.median(wall), 6),
              "mean_wall", round(statistics.mean(wall), 6),
              "slots_per_wall_second", round(32768 / statistics.mean(wall), 2))
    batched(folder, blocks, modes)


def batched(folder, blocks, modes):
    # PLS1 has a fixed header, failure set and 960 permutations. Require the
    # shared tables to be identical before concatenating the variable plans.
    parts = [(folder / f"r{i}.plans").read_bytes() for i in blocks]
    headers = [struct.unpack_from("<3I", p) for p in parts]
    assert all(h == (0x31534c50, 32768, 78975) for h in headers)
    offset = 12 + headers[0][2] * 4 + 960 * 12
    assert all(p[8:offset] == parts[0][8:offset] for p in parts)
    slots = sum(h[1] for h in headers)
    header = struct.pack("<3I", headers[0][0], slots, headers[0][2])
    plans = FAST / "combined.plans"
    plans.write_bytes(header + parts[0][12:offset] + b"".join(p[offset:] for p in parts))
    expected = b"".join((folder / f"r{i}.fast").read_bytes() for i in blocks)
    print("combined_digest", slots, hashlib.sha256(expected).hexdigest())
    for trial in range(3):
        for exe in modes[trial:] + modes[:trial]:
            start = time.monotonic()
            result = sp.run([exe, plans, "fast"], capture_output=True, check=True)
            wall = time.monotonic() - start
            if result.stdout != expected:
                raise ValueError(f"{exe} combined output mismatch")
            inner = float(re.search(rb"98304 slots in ([0-9.]+) seconds", result.stderr)[1])
            print("combined", trial, exe.name, inner, round(wall, 6))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["build", "orbit", "sieve", "controls", "wide", "all"])
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run without Python optimization")
    print("available_cpus", CORES, "phase", args.phase)
    if args.phase == "wide":
        build(standalone=True)
        orbit(standalone=True)
    for action in (build, orbit, sieve, controls):
        if args.phase in (action.__name__, "all"):
            action()
