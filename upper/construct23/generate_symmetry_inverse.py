"""Generate candidate inverse indices. SymmetryInverse checks them in the kernel."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
text = (ROOT / "lean/Fto/Symmetry.lean").read_text()


def rows(start, end):
    part = text.split(start, 1)[1].split(end, 1)[0]
    return [(int(a, 16).to_bytes(60, "little"), int(b, 16).to_bytes(60, "little"))
            for a, b in re.findall(r"⟨0x([0-9a-f]+), 0x([0-9a-f]+),", part)]


rot = rows("private def rotations : Array Row := #[", "private def relabelings")
col = rows("private def relabelings : Array Row := #[", "private def rRow")
assert len(rot) == 12 and len(col) == 48
actions = {}
for r, (rp, _) in enumerate(rot):
    for c, (cp, cc) in enumerate(col):
        p = bytes(cp[rp[i]] for i in range(60))
        actions[p, cc] = r*48+c
assert len(actions) == 576
inverse = {}
for (p, c), i in actions.items():
    ip = bytes(p.index(j) for j in range(60))
    ic = bytes(c.index(j) for j in range(60))
    inverse[i] = actions[ip, ic]
packed = sum(inverse[i] << (10*i) for i in range(576))
(HERE / "SymmetryInverseData.lean").write_text("""import Fto.Symmetry
namespace Fto.Construct23.SymmetryInverse
open Fto
def inverseData : Nat := 0x""" + format(packed, "x") + """
def inverseIndex (a : Symmetry.Index) : Symmetry.Index :=
  let n := (inverseData >>> (10*(48*a.1.val+a.2.val))) % 1024
  (Fin.ofNat 12 (n / 48), Fin.ofNat 48 (n % 48))
end Fto.Construct23.SymmetryInverse
""")
