"""Emit exact indexed-complement proofs for the frozen four-body snapshot."""
from pathlib import Path
import json
D = Path(__file__).with_name("closure180-audit")

def main():
    data = json.loads((D/"audit.json").read_text())
    assert data["input_sha256"] == "fc02d4ae6172b122709b5f3a7ca702d42f178324ce00637be5593e1a0b7d0ca3"
    lines = ["import ResidualMasks", "namespace Fto.Construct23.Closure180Masks",
             "open Fto.Construct23.ResidualMasks",
             "set_option maxHeartbeats 200000000", "set_option maxRecDepth 10000",
             "set_option exponentiation.threshold 20000"]
    for r in data["bodies"]:
        t, holes, mask = r["task"], r["missing"], r["mask_hex"]
        assert len(holes)==len(set(holes)) and all(0<=i<11520 for i in holes)
        assert int(mask,16) ^ sum(1<<i for i in holes) == (1<<11520)-1
        lines += [f"def mask{t} : Nat := {mask}",
                  f"def holes{t} : List Nat := [" + ",".join(map(str,holes)) + "]",
                  f"theorem partition{t} (i : Fin 11520) :",
                  f"    (mask{t}).testBit i.val = false ↔ i.val ∈ holes{t} :=",
                  f"  list_complement holes{t} i (by decide +kernel) (by decide +kernel)",
                  f"theorem count{t} : (holes{t}).length = {len(holes)} := by decide +kernel",
                  f"theorem unique{t} : (holes{t}).Nodup := by decide +kernel"]
    lines += ["#print axioms partition0","end Fto.Construct23.Closure180Masks"]
    (D/"Masks.lean").write_text("\n".join(lines)+"\n")

if __name__ == "__main__": main()
