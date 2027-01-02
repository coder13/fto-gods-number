"""Add the five cheapest long-middle endpoints to the frozen 24-base family."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lower/h200"))
from model import frames, play

source = gzip.decompress((HERE / "long_middle_receipts.jsonl.gz").read_bytes())
assert hashlib.sha256(source).hexdigest() == (
    "79d5262800d7d327c2fda7ee5e2e3371ab9ed1ad2972599121a9e89eda269b1f")
rows = [json.loads(line) for line in source.splitlines()]
rows = [r for r in rows if r["cost"] <= 11]
assert len(rows) == 5 and all(r["cost"] == 11 for r in rows)
records = []
for r in rows:
    x = bytes.fromhex(r["state"])
    word = [int(c,16) for c in r["solution"]]
    frame = frames.index(play(x,word))
    packed = sum(v << (6*i) for i,v in enumerate(x))
    sig = 0
    for v in x[24:]:
        sig = 64*sig+v
    records.append(f"(⟨{frame}, [{','.join(map(str,word))}]⟩, {packed}, {sig})")
out = """import MultiBaseCornerData
namespace Fto.Construct23.ExtendedCorner
open Fto
def extra : List ((Fin 12 × List Move) × Nat × Nat) := [
""" + ",\n".join(records) + """
]
def row (i : Fin 29) : (Fin 12 × List Move) × Nat × Nat :=
  if h : i.val < 24 then MultiBaseCorner.row ⟨i.val,h⟩
  else extra.getD (i.val-24) ((0,[]),0,0)
def packedSite := MultiBaseCorner.packedSite
end Fto.Construct23.ExtendedCorner
"""
(HERE / "ExtendedCornerData.lean").write_text(out)
