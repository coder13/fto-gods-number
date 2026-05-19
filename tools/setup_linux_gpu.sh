#!/usr/bin/env bash
set -euo pipefail

BUILD_DIR="build-linux"
CUDA_ARCH="${FTO_CUDA_ARCHITECTURES:-native}"
INSTALL_DEPS=0
RUN_TESTS=1

usage() {
  cat <<'EOF'
Usage: tools/setup_linux_gpu.sh [options]

Options:
  --install-deps        Install common Ubuntu build dependencies with apt.
  --build-dir DIR       Build directory. Default: build-linux.
  --cuda-arch VALUE     CUDA architecture. Default: $FTO_CUDA_ARCHITECTURES or native.
                        Useful values: native, 86=RTX 3050, 89=Ada/L4/L40S/4090, 90=H100/H200.
  --no-tests            Build only; skip fto_tests and ctest.
  -h, --help            Show this help.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --install-deps)
      INSTALL_DEPS=1
      shift
      ;;
    --build-dir)
      BUILD_DIR="${2:?missing value for --build-dir}"
      shift 2
      ;;
    --cuda-arch)
      CUDA_ARCH="${2:?missing value for --cuda-arch}"
      shift 2
      ;;
    --no-tests)
      RUN_TESTS=0
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ "$INSTALL_DEPS" -eq 1 ]]; then
  if [[ -r /etc/os-release ]]; then
    # shellcheck disable=SC1091
    . /etc/os-release
  fi
  if [[ "${ID:-}" != "ubuntu" && "${ID_LIKE:-}" != *"debian"* ]]; then
    echo "--install-deps currently supports Ubuntu/Debian-like images only." >&2
    exit 1
  fi
  sudo apt-get update
  sudo apt-get install -y build-essential git ninja-build python3 cmake
fi

if ! command -v cmake >/dev/null 2>&1; then
  echo "cmake is required. Install CMake 3.24+ before running this script." >&2
  exit 1
fi

if ! cmake -P tools/verify_cmake_version.cmake >/dev/null 2>&1; then
  echo "CMake 3.24+ is required. The apt version on older Ubuntu images may be too old." >&2
  echo "Use a CUDA/deep-learning image with newer CMake, Kitware apt packages, or pipx/pip install cmake." >&2
  exit 1
fi

if ! command -v nvcc >/dev/null 2>&1; then
  echo "nvcc was not found on PATH. Use a CUDA/deep-learning image or install the CUDA toolkit." >&2
  exit 1
fi

if command -v nvidia-smi >/dev/null 2>&1; then
  nvidia-smi
else
  echo "warning: nvidia-smi was not found; continuing because nvcc is available." >&2
fi

echo "configure build_dir=${BUILD_DIR} cuda_arch=${CUDA_ARCH}"
cmake -S . -B "${BUILD_DIR}" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DFTO_CUDA_ARCHITECTURES="${CUDA_ARCH}"

echo "build"
cmake --build "${BUILD_DIR}" --config Release

if [[ "$RUN_TESTS" -eq 1 ]]; then
  echo "run fto_tests"
  "${BUILD_DIR}/fto_tests"
  echo "run ctest"
  ctest --test-dir "${BUILD_DIR}" --output-on-failure
fi

mkdir -p data/benchmarks data/bridges data/proofs tests/cases

cat <<EOF

Linux GPU build is ready.

Next steps after copying the VM artifact bundle:
  ${BUILD_DIR}/fto_handoff_manifest --root . --verify --out data/handoff_manifest.txt
  pwsh -NoProfile -ExecutionPolicy Bypass -File ./tools/benchmark_verify.ps1 \\
    -CasePath tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower22.txt \\
    -Profile gpu-recursive -Iterations 1 \\
    -RunName vm_lower22_p5_d12_4surv_legacy \\
    -GpuPrefixDepth 5 -GpuPrefixBatch 262144 \\
    -GpuRecursiveDepth 12 -GpuRecursiveBatch 262144 \\
    -MaxActiveSurvivors 4 -StartDepth 21 -AssumeNoSolutionThrough 20 \\
    -GpuLegacyHeuristic

If PowerShell is not installed on the VM, run fto_verify_cases directly:
  ${BUILD_DIR}/fto_verify_cases --cases tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower22.txt \\
    --jsonl --proof-out data/benchmarks/vm_lower22_p5_d12_4surv_legacy.proof.jsonl \\
    --start-depth 21 --assume-no-solution-through 20 \\
    --gpu-prefix-depth 5 --gpu-prefix-batch 262144 \\
    --gpu-recursive-ida --gpu-recursive-depth 12 --gpu-recursive-batch 262144 \\
    --gpu-legacy-heuristic --max-active-survivors 4
EOF
