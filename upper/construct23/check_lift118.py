"""Check frozen lift78 Lean receipts sequentially with one Lean thread."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import time

ROOT = Path(__file__).resolve().parents[2]
D = Path(__file__).with_name("lift118-audit")

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    files = sorted((D / "lean").glob("Part*.lean"), key=lambda p:int(p.stem[4:]))
    assert len(files) == 3
    env = dict(os.environ)
    env["PATH"] = "/private/tmp/fto-lean-4.37.1/bin:" + env["PATH"]
    results = []
    for p in files:
        tic = time.monotonic()
        out = subprocess.run(["lake", "env", "lean", "-j1", str(p)], cwd=ROOT/"lean",
                             env=env, text=True, capture_output=True)
        assert out.returncode == 0 and "sorryAx" not in out.stdout + out.stderr, (p, out.stdout, out.stderr)
        results.append(dict(file=p.name, sha256=sha(p), seconds=round(time.monotonic()-tic, 3),
                            output=out.stdout.strip()))
    (D / "lean-audit.json").write_text(json.dumps(results, indent=2) + "\n")
    print("Kernel checked", len(files), "files, 16 receipts in", round(sum(r["seconds"] for r in results), 2), "seconds")

if __name__ == "__main__":
    main()
