"""Kernel-check newly covered corners in the frozen bank delta."""
from pathlib import Path
import json, hashlib, os, subprocess, time
from emit_lift78 import emit
ROOT = Path(__file__).resolve().parents[2]
D = Path(__file__).with_name("body307-delta")
rows = [r for r in json.loads((D/"receipts.json").read_text()) if not r["previous_indexed"]]
out = D/"lean"
out.mkdir(exist_ok=True)
parts = []
for i in range(0,len(rows),6):
    p = out/f"Part{i//6}.lean"
    p.write_text(emit(rows[i:i+6],i//6).replace("Lift78","BankDelta307"))
    parts.append(p)
env = dict(os.environ,PATH="/private/tmp/fto-lean-4.37.1/bin:"+os.environ["PATH"])
checks = []
for p in parts:
    t = time.monotonic()
    r = subprocess.run(["lake","env","lean","-j1",str(p)],cwd=ROOT/"lean",
                       env=env,text=True,capture_output=True)
    assert r.returncode == 0 and "sorryAx" not in r.stdout+r.stderr, (p,r.stdout,r.stderr)
    checks.append(dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                       seconds=round(time.monotonic()-t,3),output=r.stdout.strip()))
(D/"lean-audit.json").write_text(json.dumps(checks,indent=2)+"\n")
print("Kernel checked",len(rows),"additional receipts")
