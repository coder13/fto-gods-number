"""Emit only the 24 witnesses beyond the kernel-checked lift78 snapshot."""
from pathlib import Path
import json
from emit_lift78 import emit

D = Path(__file__).with_name("lift102-audit")
old = json.loads((D.parent / "lift78-audit/lift78.json").read_text())
keys = {r["canonical_sha256"] for r in old}
rows = sorted((r for r in json.loads((D / "join102.json").read_text())
               if r["canonical_sha256"] not in keys), key=lambda r:r["index"])
assert len(rows) == 24
out = D / "lean"
out.mkdir(exist_ok=True)
for j in range(0, len(rows), 6):
    (out / f"Part{j//6}.lean").write_text(
        emit(rows[j:j+6], j//6).replace("Lift78", "Lift102"))
