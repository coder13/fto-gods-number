"""Bound the extended search by absolute local wall time. Re-run to resume."""
from datetime import datetime
from pathlib import Path
import os
import subprocess
import sys
import time

root = Path(__file__).resolve().parent
cutoff = int(datetime.fromisoformat(sys.argv[1]).timestamp())
solver = Path(sys.argv[2]).resolve() if len(sys.argv) >= 3 else root/"target/release/solve-list"
if not solver.exists() or not Path("extended.txt").exists():
    raise SystemExit("Run from the data directory with the built solver and extended.txt")
def run_before(cmd, output):
    if time.time() + 60 >= cutoff:
        raise SystemExit("Insufficient time left")
    with open(output, "wb") as dst:
        with subprocess.Popen(cmd, stdout=dst) as job:
            try:
                while time.time() < cutoff:
                    try:
                        return job.wait(timeout=min(2, max(0, cutoff-time.time())))
                    except subprocess.TimeoutExpired:
                        pass
                raise SystemExit("Stopped at the requested deadline")
            finally:
                if job.poll() is None:
                    job.kill()

print("Stop by",datetime.fromtimestamp(cutoff).astimezone().isoformat(),flush=True)
for attempt in range(2):
    rc = run_before([solver, "extended.txt", str(cutoff)], "extended.tsv.part")
    if rc == 0:
        break
    if rc != 2 or time.time()+60 >= cutoff:
        raise SystemExit(rc)
else:
    raise SystemExit("Unsolved cases remain. See timeout indices above.")
os.replace("extended.tsv.part", "extended.tsv")
rc = run_before([sys.executable, root/"convert.py", "extended.tsv", "extended-native.txt.part"], "replay.log")
if rc != 0:
    raise SystemExit(rc)
os.replace("extended-native.txt.part", "extended-native.txt")
print(Path("replay.log").read_text(),flush=True)
