"""Generate a single kernel-checkable theorem for the frozen indexed union."""
from pathlib import Path
import json, hashlib
from emit_lift78 import emit
ROOT = Path(__file__).resolve().parents[2]
D = Path(__file__).with_name("indexed-kernel205")

def main():
    rows = sorted(json.loads((D.parent/"join205-verified/join205.json").read_text()),
                  key=lambda r:r["index"])
    assert len(rows) == len({r["index"] for r in rows}) == 205
    # The emitter creates a separate namespace and concrete within proofs.
    text = emit(rows,0).replace("Lift78","Indexed205")
    end = "end Fto.Construct23.Indexed205.Part0"
    assert text.endswith(end+"\n")
    text = text[:-len(end+"\n")]
    ids = [r["index"] for r in rows]
    text += "\ndef targets : List State := [" + ",".join(f"s{i}" for i in ids) + "]\n"
    text += "theorem allCovered : ∀ s ∈ targets, within s 23 := by\n"
    text += "  unfold targets\n  exact "
    text += "".join(f"List.forall_mem_cons.mpr ⟨receipt{i}, " for i in ids)
    text += "(by simp)" + "⟩"*len(ids) + "\n"
    text += "#print axioms allCovered\n" + end + "\n"
    (D/"All205.lean").write_text(text)
    print(hashlib.sha256(text.encode()).hexdigest())

if __name__ == "__main__":
    main()
