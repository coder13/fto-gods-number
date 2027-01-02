"""Emit kernel-checkable full-state witnesses for the frozen lift78 set."""
from pathlib import Path
import json

D = Path(__file__).with_name("lift78-audit")
OUT = D / "lean"

def emit(rows, part):
    lines = [
        "import Fto.Model",
        f"namespace Fto.Construct23.Lift78.Part{part}",
        "set_option maxHeartbeats 8000000",
        "set_option maxRecDepth 8192",
    ]
    for r in rows:
        n = int.from_bytes(bytes.fromhex(r["state"]), "little")
        w = ",".join(str(int(c, 16)) for c in r["word"])
        g, i = r["goal"], r["index"]
        lines += [
            f"def s{i} : State := readSite 0x{n:x}",
            f"def w{i} : List Move := [{w}]",
            f"theorem receipt{i} : within s{i} 23 := by",
            f"  refine ⟨w{i}, by decide +kernel, ⟨{g}, ?_⟩⟩",
            "  funext i",
            f"  have h : ∀ j : Site, run s{i} w{i} j =",
            f"      solved (Fin.ofNat 60 (readSite (frameRow {g}) j)) := by decide +kernel",
            "  exact h i",
        ]
    lines += [f"#print axioms receipt{rows[0]['index']}",
              f"end Fto.Construct23.Lift78.Part{part}"]
    return "\n".join(lines) + "\n"

if __name__ == "__main__":
    rows = sorted(json.loads((D / "lift78.json").read_text()), key=lambda r:r["index"])
    OUT.mkdir(exist_ok=True)
    for j in range(0, len(rows), 6):
        (OUT / f"Part{j//6}.lean").write_text(emit(rows[j:j+6], j//6))
