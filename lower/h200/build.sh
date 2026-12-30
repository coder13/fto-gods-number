#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
mkdir -p data/lower-gpu
case "${1:-}" in
  cpu) "${CXX:-c++}" -std=c++17 -O3 -Wall -Wextra -x c++ lower/h200/engine.cu -o data/lower-gpu/engine-cpu ;;
  gpu) nvcc -std=c++17 -O3 -lineinfo -arch="${GPU_ARCH:-sm_90}" lower/h200/engine.cu -o data/lower-gpu/engine-gpu ;;
  *) echo "usage: bash lower/h200/build.sh cpu|gpu" >&2; exit 1 ;;
esac
