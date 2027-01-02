"""Export the 24 frozen named palettes for projection-only word censuses."""
from pathlib import Path
import json,os,sys
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
plan=json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
palettes=[bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
assert len(palettes)==24 and all(len(p)==12 for p in palettes)
(root/"named-palettes.bin").write_bytes(b"".join(palettes))
