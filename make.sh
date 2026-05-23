#!/usr/bin/env bash
set -euo pipefail

BUILD_DIR="${BUILD_DIR:-build}"
CUDA_ARCH="${1:-${FTO_CUDA_ARCHITECTURES:-native}}"

cmake -S . -B "$BUILD_DIR" -DFTO_CUDA_ARCHITECTURES="$CUDA_ARCH"
cmake --build "$BUILD_DIR" --config Release

echo
echo "Built FTO client app."
echo "Run $BUILD_DIR/fto_client_app to open the worker UI."
