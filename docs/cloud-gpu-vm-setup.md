# Cloud GPU VM Setup

This is the short path for benchmarking the current verifier on a rented Linux
GPU VM.

## Pick The VM Image

Prefer an Ubuntu or CUDA/deep-learning image with:

```text
NVIDIA driver
CUDA toolkit with nvcc
CMake 3.24+
Ninja
git
```

If the image has drivers but not build tools, the setup script can install
common Ubuntu packages. Older Ubuntu apt repositories may still provide a CMake
older than 3.24; in that case install a newer CMake from the image vendor,
Kitware packages, or Python/pip tooling before building.

## Clone And Build

```bash
git clone https://github.com/coder13/fto-gods-number.git
cd fto-gods-number
git checkout main
chmod +x tools/setup_linux_gpu.sh
./tools/setup_linux_gpu.sh --cuda-arch native
```

If the VM image is bare Ubuntu and already has working NVIDIA drivers/CUDA:

```bash
./tools/setup_linux_gpu.sh --install-deps --cuda-arch native
```

Useful explicit CUDA architectures:

```text
86: RTX 3050
89: Ada cards such as RTX 4090, L4, L40S, RTX 6000 Ada
90: H100/H200
native: build for the GPU visible to CMake on this VM
```

## Copy The Artifact Bundle

On Windows, create the bundle from the repo root:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\package_vm_handoff.ps1
```

Copy `out\fto_vm_handoff.zip` to the VM, then unpack it at the repository root:

```bash
unzip fto_vm_handoff.zip -d fto-gods-number
cd fto-gods-number
sha256sum -c VM_ARTIFACTS.sha256
./build-linux/fto_handoff_manifest --root . --verify --out data/handoff_manifest.txt
```

The bundle contains only the artifacts needed for the current lower22 verifier
benchmark:

```text
data/edge_full_3050.pdb
data/edge_full_3050.pdb.meta.txt
data/bridges/center_bridge_o0_m1_c0..c3.pdb + metadata
data/bridges/center_bridge_o1_m0_c0..c3.pdb + metadata
tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.txt
tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower22.txt
data/proofs/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl + sidecars
```

It intentionally does not include old logs, checkpoint directories, smoke PDBs,
candidate chunks, or build outputs.

## First Benchmark

Run this first so we can compare the VM directly against the RTX 3050:

```bash
./build-linux/fto_verify_cases \
  --cases tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower22.txt \
  --jsonl \
  --proof-out data/benchmarks/vm_lower22_p5_d12_4surv_legacy.proof.jsonl \
  --start-depth 21 \
  --assume-no-solution-through 20 \
  --gpu-prefix-depth 5 \
  --gpu-prefix-batch 262144 \
  --gpu-recursive-ida \
  --gpu-recursive-depth 12 \
  --gpu-recursive-batch 262144 \
  --gpu-legacy-heuristic \
  --max-active-survivors 4
```

RTX 3050 comparison target:

```text
bounded lower22 p5/d12 legacy auto checkpoint:
wall time about 64.2s
case time about 51.7s
nodes about 2.539B
wall throughput about 39.6M nodes/s
```

Do not include `--checkpoint-survivors 1` in the first comparison benchmark.
That flag is for resume smoke tests and was slower on the 3050.

## Longer Benchmark

If the first benchmark looks healthy, increase the sample:

```bash
./build-linux/fto_verify_cases \
  --cases tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower22.txt \
  --jsonl \
  --proof-out data/benchmarks/vm_lower22_p5_d12_64surv_legacy.proof.jsonl \
  --start-depth 21 \
  --assume-no-solution-through 20 \
  --gpu-prefix-depth 5 \
  --gpu-prefix-batch 262144 \
  --gpu-recursive-ida \
  --gpu-recursive-depth 12 \
  --gpu-recursive-batch 262144 \
  --gpu-legacy-heuristic \
  --max-active-survivors 64
```

For the actual lower22 proof, remove `--max-active-survivors`.

## Files To Bring Back

After a benchmark, copy back:

```text
data/benchmarks/*.proof.jsonl
data/benchmarks/*.metrics.jsonl
data/benchmarks/*.branches.jsonl
data/handoff_manifest.txt
```

If a real proof run is started, preserve the corresponding proof JSONL,
checkpoint JSONL, metrics JSONL, branch ledger JSONL, and final handoff
manifest before shutting the VM down.
