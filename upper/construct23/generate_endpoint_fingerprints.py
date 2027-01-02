"""Generate proposed seven-site fingerprints; Lean checks physical linkage separately."""
import re
from pathlib import Path
root = Path(__file__).resolve().parents[2]
sym = (root / 'lean/Fto/Symmetry.lean').read_text()
def rows(start, end):
    return [(int(x,16).to_bytes(60,'little'), int(y,16).to_bytes(60,'little'))
            for x,y in re.findall(r'⟨0x([0-9a-f]+), 0x([0-9a-f]+),',
                                  sym.split(start,1)[1].split(end,1)[0])]
rot = rows('private def rotations : Array Row := #[','private def relabelings')
rel = rows('private def relabelings : Array Row := #[','private def rRow')
states = [[(int(a) >> (6*i)) % 64 for i in range(60)]
          for name in ['MultiBaseCornerData','ExtendedCornerData']
          for a,b in re.findall(r'⟩, (\d+), (\d+)\)',
              (root / f'upper/construct23/{name}.lean').read_text())]
assert len(states) == 29 and len(rot) == 12 and len(rel) == 48
codes = []
for x in states:
    row = []
    for rp,_ in rot:
        for cp,cc in rel:
            n = 0
            for i in [24,25,28,30,34,29,47]:
                n = 64*n + cc[x[cp[rp[i]]]]
            row.append(n)
    codes.append(row)
assert len(set(sum(codes,[]))) == 29*576

flat = sum(codes, [])
order = sorted(range(len(flat)), key=flat.__getitem__)
ranks = [0] * len(flat)
for rank, key in enumerate(order):
    ranks[key] = rank


def chunk_defs(name, typ, xs, render):
    chunks = [xs[i:i+576] for i in range(0,len(xs),576)]
    defs = [f"private def {name}{i} : Array {typ} := #[" +
            ",".join(render(x) for x in chunk) + "]"
            for i,chunk in enumerate(chunks)]
    defs.append(f"def {name} : Array (Array {typ}) := #[" +
                ",".join(f"{name}{i}" for i in range(len(chunks))) + "]")
    return "\n".join(defs)
out = root / 'upper/construct23/EndpointFingerprintData.lean'
out.write_text("""import Std
namespace Fto.Construct23.EndpointFingerprintData
set_option maxRecDepth 100000
""" + chunk_defs("entries", "(Nat × Nat)", order, lambda k: f"({flat[k]},{k})") +
    "\n" + chunk_defs("ranks", "Nat", ranks, str) +
    "\nend Fto.Construct23.EndpointFingerprintData\n")
