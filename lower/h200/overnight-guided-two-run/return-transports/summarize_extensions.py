"""Collect completed projection runs without treating interrupted runs as proofs."""
from pathlib import Path
import json
root=Path(__file__).resolve().parent
rows=[]
for s in range(24):
    path=root/("body-extend7-full-s07.jsonl" if s==7 else f"body-extend-s{s:02}.jsonl")
    stop=[json.loads(l) for l in path.read_text().splitlines() if l.startswith("{")][-1]
    assert stop["event"]=="stop" and stop["slice"]==s and stop["complete"]
    assert sum(stop["settled_hist"])==stop["reached"]<=239500800
    rows.append(stop)
out=dict(scope="Depth-seven arbitrary projected heads followed by charged ≤6-turn named-palette-preserving segments. Corners and opposite centers omitted.",
         edge_population=239500800,rows=rows)
(root/"body-extensions7.json").write_text(json.dumps(out,indent=2)+"\n")
print("complete",len(rows),"range",min(r["reached"] for r in rows),max(r["reached"] for r in rows))
