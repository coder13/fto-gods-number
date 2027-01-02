# Workflows

## Release Worker

Binary users download a GitHub Release zip, extract it, and open
`fto_client_app`. The app opens a local browser UI, asks only for the
facilitator URL, prepares missing PDB tables, claims jobs, and reports progress
through the UI log.

Source users build the same app first:

```text
native\make.bat
```

or:

```bash
chmod +x native/make.sh
./native/make.sh
```

Then open `build/fto_client_app` or `build\fto_client_app.exe`.

## Release Bundle

Built binaries are not committed. After a Release build, create the zip that
should be attached to GitHub Releases:

```bash
cmake --build build --target package --config Release
```

The bundle includes the worker UI, helper executables, and tracked case files.
Generated PDBs, logs, proof reports, and release zips stay out of git.

## Facilitator

The facilitator is campaign infrastructure. It assigns jobs to worker apps:

```bash
python3 native/tools/fto_distributed_facilitator.py \
  --batch-start 0 \
  --batch-end 999999 \
  --case-file tests/cases/shallow_cases.txt \
  --case-batch-count 64 \
  --verifier-arg=--gpu-prefix-depth \
  --verifier-arg 5 \
  --verifier-arg=--gpu-prefix-batch \
  --verifier-arg 262144 \
  --verifier-arg=--gpu-recursive-ida \
  --verifier-arg=--gpu-recursive-depth \
  --verifier-arg 12 \
  --verifier-arg=--gpu-recursive-batch \
  --verifier-arg 262144 \
  --verifier-arg=--gpu-legacy-heuristic \
  --port 8080
```

Each claim returns the case file, batch count, batch index, and verifier args.
The worker should not require users to know those details.

## Checks

```text
build/fto_tests
build/fto_verify_cases --cases tests/cases/shallow_cases.txt
build/fto_handoff_manifest --root . --verify --out data/handoff_manifest.txt
```

Use the platform executable suffix on Windows.
