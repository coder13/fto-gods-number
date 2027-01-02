"""Generate a small packed replay pilot from frozen physical receipts."""
import argparse
import contextlib
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"upper"))
from sliced import batch

def generate(rs, out):
    assert rs and all(len(r["word"]) <= 23 for r in rs)
    with out.open("w") as f, contextlib.redirect_stdout(f):
        print("import Fto.Sliced\nnamespace Fto.Construct23.PackedPilot\nopen Fto.Sliced\nset_option maxHeartbeats 80000000\nset_option maxRecDepth 8192")
        batch([(int.from_bytes(bytes.fromhex(r["state"]),"little"),
                [int(v,16) for v in r["word"]], r["goal"]) for r in rs], "B")
        print("theorem budget : B.words.length ≤ 23 := by decide +kernel")
        for i,r in enumerate(rs):
            n = int.from_bytes(bytes.fromhex(r["state"]),"little")
            print(f"theorem state{i} : lane B.start {i} = readSite 0x{n:x} := by")
            print("  funext p")
            print(f"  have h : ∀ q : Site, lane B.start {i} q = readSite {hex(n)} q := by decide +kernel")
            print("  exact h p")
            print(f"theorem covered{i} : within (readSite 0x{n:x}) 23 := by")
            print(f"  rw [← state{i}]")
            print("  exact weaken (replayBound B (by")
            print("    have h := BChecked")
            print("    simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h")
            print(f"    exact h.2) ⟨{i},by decide⟩) budget")
        print("#print axioms covered0\nend Fto.Construct23.PackedPilot")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("receipts", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--count", type=int, default=4)
    a = p.parse_args()
    assert 0 < a.count <= 32, "Pilot only"
    generate(json.loads(a.receipts.read_text())[:a.count], a.output)
