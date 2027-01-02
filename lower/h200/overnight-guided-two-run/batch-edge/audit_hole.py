"""Resume the independent corner-driven audit of one restricted-route hole."""
from pathlib import Path
import datetime,json,subprocess,time,sys,os
root=Path(__file__).resolve().parent;work=root.parent
model=work/"model.bin"
deadline=float(os.environ.get("FTO_DEADLINE",time.time()+6*3600))
t=time.monotonic()
for frame in range(12):
    path=root/f"target-hole-f{frame:02}.log"
    if path.exists() and '"event":"stop"' in path.read_text():continue
    if time.time()+600>deadline:raise SystemExit("deadline")
    with path.open("w") as f:
        r=subprocess.run([str(work/"target_exclude"),str(model),str(root/"restricted-hole.hex"),
            str(frame),str(frame+1)],stderr=f,stdout=subprocess.DEVNULL,timeout=600)
    if r.returncode:raise SystemExit(f"frame {frame}: exit {r.returncode}")
    print("completed",frame,flush=True)
rows=[]
for frame in range(12):
    path=root/f"target-hole-f{frame:02}.log"
    stop=next(json.loads(s) for s in path.read_text().splitlines() if s.startswith('{"event":"stop"'))
    assert not stop["found"];rows.append(stop)
report=dict(scope="Independent corner-driven join for one fixed target under the same ≤8 base, deterministic ≤3 bridge, two-run route.",
    target=json.loads((root/"restricted-hole.json").read_text()),frames=rows,
    total_nodes=sum(r["nodes"] for r in rows),total_native_seconds=sum(r["elapsed_s"] for r in rows),
    planted_control="target-control.log found a 6-turn planted two-run witness",
    limitation="No route in the restricted class. Unrestricted distance remains unknown.")
(root/"restricted-hole-audit.json").write_text(json.dumps(report,indent=2)+"\n")
print("complete",report["total_nodes"],report["total_native_seconds"],flush=True)
