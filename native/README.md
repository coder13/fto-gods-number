# Native engine and worker tools

[Research home](../README.md) · [Worker manual](../docs/worker.md) · [GPU setup](../docs/cloud-gpu-vm-setup.md)

Run commands from the **repository root**. CMake 3.24 or newer and a C++17 compiler are sufficient for the CPU tests.

```sh
cmake -S . -B build -DFTO_ENABLE_CUDA=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
```

Use a separate build directory when changing CUDA settings. On a CUDA host run `bash native/make.sh` or `native\make.bat` from the root with a fresh build directory. The default architecture is native. The [worker instructions](../docs/worker.md) cover architecture selection, PDB generation, handoff and monitoring.

- [include/fto](include/fto/) contains the public headers. [src](src/) contains move generation, ranking, search and CUDA kernels.
- [tools](tools/) contains the CLI, client app, facilitator, monitors and table utilities. [lower](../lower/) contains the verification and candidate executables.
- The [CMake project](../CMakeLists.txt), [tests](../tests/), local data directory and release packaging remain rooted at the repository top level. Target names and test case paths are unchanged.

The native CLI uses its own move naming and some commands test a fixed goal. Consult the [metric and frame guidance](../lower/README.md) before interpreting a search as an exclusion for regular FTO.
