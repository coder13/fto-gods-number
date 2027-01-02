"""Generate and check the 115 indexed row-307 physical receipts."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import time
from emit_lift78 import emit

ROOT = Path(__file__).resolve().parents[2]
D = Path(__file__).with_name("index307-audit")
out = D/"lean"
out.mkdir(exist_ok=True)
rows = sorted(json.loads((D/"receipts.json").read_text()), key=lambda r:r["index"])
assert len(rows) == 115
for i in range(0,len(rows),6):
    (out/f"Part{i//6}.lean").write_text(emit(rows[i:i+6],i//6).replace("Lift78","Index307"))
env = dict(os.environ)
env["PATH"] = "/private/tmp/fto-lean-4.37.1/bin:" + env["PATH"]
checks = []
for p in sorted(out.glob("Part*.lean"), key=lambda p:int(p.stem[4:])):
    t = time.monotonic()
    r = subprocess.run(["lake","env","lean","-j1",str(p)], cwd=ROOT/"lean",
                       env=env, text=True, capture_output=True)
    assert r.returncode == 0 and "sorryAx" not in r.stdout+r.stderr, (p,r.stdout,r.stderr)
    checks.append(dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                       seconds=round(time.monotonic()-t,3), output=r.stdout.strip()))
(D/"lean-audit.json").write_text(json.dumps(checks,indent=2)+"\n")
print("Kernel checked",len(rows),"receipts in",round(sum(c["seconds"] for c in checks),2),"seconds")
