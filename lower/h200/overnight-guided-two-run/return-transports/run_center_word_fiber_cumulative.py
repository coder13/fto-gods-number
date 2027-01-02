"""Run the CPU-only count with a wall-clock and memory-pressure stop."""
from datetime import datetime, time as clock_time
from pathlib import Path
import json, os, re, subprocess, time

root = Path(__file__).resolve().parent
deadline = (datetime.fromisoformat(os.environ["FTO_STOP_AT"])
            if "FTO_STOP_AT" in os.environ else datetime.combine(datetime.now().date(), clock_time(5, 45)))
log_path = root/"center-word-cumulative-run.log"
status_path = root/"center-word-cumulative-status.json"
def free_percent():
    result = subprocess.run(["memory_pressure", "-Q"], capture_output=True, text=True,
                            timeout=10, check=True)
    match = re.search(r"free percentage:\s*(\d+)%", result.stdout)
    if not match:
        raise RuntimeError("Cannot read memory pressure")
    return int(match.group(1))
initial = free_percent()
if datetime.now() >= deadline or initial < 55:
    raise SystemExit(f"Not launched. Free memory {initial}%, deadline {deadline}.")
try:
    os.nice(5)
except PermissionError:
    pass
cmd = [str(root/"center_word_fiber_cumulative"), *map(str, (
    root/"center-codes.bin", root/"fiber-actions.bin", root/"center-word-fiber-moves.bin",
    root/"center-word-fiber-goals.bin", root/"center-word-all-source-keys.bin",
    root/"center-word-cumulative-counts.bin"))]
started = datetime.now()
reason = "completed"
low = 0
with log_path.open("w", buffering=1) as log:
    p = subprocess.Popen(cmd, stdout=log, stderr=log)
    while p.poll() is None:
        try:
            free = free_percent()
            low = low+1 if free < 20 else 0
            log.write(json.dumps(dict(stage="supervisor", local_time=datetime.now().isoformat(),
                                      free_percent=free))+"\n")
            if (root/"center-word-cumulative-stop").exists():
                reason = "local stop requested"
            elif datetime.now() >= deadline:
                reason = "wall-clock deadline"
            elif free < 15 or low >= 2:
                reason = "memory pressure"
        except Exception as e:
            reason = "memory monitor failure: "+str(e)
        if reason != "completed":
            p.terminate()
            try:
                p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                p.kill()
            break
        for _ in range(30):
            if p.poll() is not None:
                break
            time.sleep(1)
    code = p.wait()
if code and reason == "completed":
    reason = "native failure"
status = dict(started=started.isoformat(), ended=datetime.now().isoformat(),
              deadline=deadline.isoformat(), initial_free_percent=initial,
              exit_code=code, reason=reason, cpu_only=True)
status_path.write_text(json.dumps(status, indent=2)+"\n")
print(json.dumps(status), flush=True)
