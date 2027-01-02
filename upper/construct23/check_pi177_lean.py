"""Check generated Pi177 families sequentially with the local Lean toolchain."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
import time
from pi177_certificates import audit, lean_family

ROOT = Path(__file__).resolve().parents[2]
FILES = Path(__file__).with_name("pi177") / "lean"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    files = sorted(FILES.glob("F_*.lean"))
    if len(files) != 16:
        raise ValueError("expected 16 generated families")
    rows, _ = audit()
    for path, v in zip(files, sorted(rows), strict=True):
        if path.name != "F_" + v + ".lean" or path.read_text() != lean_family(v, rows[v]):
            raise ValueError("generated family differs from frozen receipts: " + path.name)
    results = []
    with tempfile.TemporaryDirectory(prefix="fto-pi177-") as temp:
        env = dict(os.environ, LEAN_PATH=temp)
        base = ROOT / "upper/construct23"
        cmd = ["lake", "env", "lean", "-j1"]
        subprocess.run(cmd + ["--root=" + str(base), "-o", temp + "/TritOwnership.olean",
                              str(base / "TritOwnership.lean")],
                       cwd=ROOT / "lean", env=env, check=True, timeout=60)
        for path in files:
            start = time.monotonic()
            p = subprocess.run(cmd + [str(path)], cwd=ROOT / "lean", env=env,
                               capture_output=True, text=True, timeout=60)
            if p.returncode:
                raise RuntimeError(path.name + ": " + p.stdout + p.stderr)
            results.append({"file": path.name,
                            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                            "seconds": round(time.monotonic() - start, 3)})
            print(path.name, results[-1]["seconds"], flush=True)
    args.output.write_text(json.dumps({"checked": results, "scope":
        "labelled word equalities and costed transfer to arbitrary states"}, indent=2) + "\n")


if __name__ == "__main__":
    main()
