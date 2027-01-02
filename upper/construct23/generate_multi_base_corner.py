"""Export the 24 frozen example endpoints and their physical frame words."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lower/h200"))
from model import frames, play

SOURCE = ROOT / "lower/h200/center-fibers-audit/short-anchor-survey.json"
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == (
    "f5a0f069ddf2fab2ecb864336af8e0797596c41efa5f484718301a6fc7cc2949")
rows = json.loads(SOURCE.read_text())["slices"]
assert [r["slice"] for r in rows] == list(range(24))
records = []
for row in rows:
    ex = row["example"]
    x = bytes.fromhex(ex["state"])
    word = [int(c, 16) for c in ex["solution"]]
    frame = frames.index(play(x, word))
    packed = sum(v << (6*i) for i, v in enumerate(x))
    sig = 0
    for v in x[24:]:
        sig = 64*sig + v
    records.append(f"(⟨{frame}, [{','.join(map(str, word))}]⟩, {packed}, {sig})")
out = """import MixedCornerWordsVerified
namespace Fto.Construct23.MultiBaseCorner
open Fto
def rows : List ((Fin 12 × List Move) × Nat × Nat) := [
""" + ",\n".join(records) + """
]
def row (i : Fin 24) := rows.getD i.val ((0, []), 0, 0)
def packedSite (p : Nat) (i : Site) := (p >>> (6*i.val)) % 64
end Fto.Construct23.MultiBaseCorner
"""
(HERE / "MultiBaseCornerData.lean").write_text(out)
