"""Select one physical family per distinct transported edge reading.

Run MultiTritTables.lean first. This is a native finite selection audit.
MultiTritSymmetry.transported_inj supplies the conditional kernel theorem.
"""
import hashlib
import json
import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lower/h200"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import frames, play  # noqa: E402
from multi_trit_suffix_probe import HEAD, TAIL, suffixes  # noqa: E402

HERE = Path(__file__).resolve().parent
tables = json.loads(Path("/private/tmp/fto-multitrit-symtables.json").read_text())
positions, colors = tables
assert len(positions) == len(colors) == 576
assert all(sorted(p) == list(range(24, 36)) for p in positions)
assert all(sorted(c) == list(range(60)) for c in colors)
audit = json.loads((HERE / "MultiTritSuffixAudit.json").read_text())
new = [bytes.fromhex(row["edge_hex"]) for row in audit["controls"]]
mid = [3,12,11,12,3,12,11,12]
old = [play(frames[1], HEAD + mid + TAIL + w)[24:36] for w in suffixes()]
assert len(set(new + old)) == 177
lean = (HERE / "MultiTritSuffix.lean").read_text()
def codes(name):
    literal = lean.split(f"private def {name} : List Nat := ", 1)[1].splitlines()[0]
    return ast.literal_eval(literal)
def encode(edge):
    return sum(v << (6*j) for j, v in enumerate(edge))
# These lists are linked to physical Lean readings by new_link and old_link.
assert list(map(encode, new)) == codes("newCodes")
assert list(map(encode, old)) == codes("oldCodes")

def image(p, c, edge):
    return bytes(c[edge[j - 24]] for j in p)

# First choose old representatives so the reported addition has distinct
# edge readings from the entire old transported edge set.
selected = {}
orbits = []
for edge in old + new:
    orbits.append(frozenset(image(p, c, edge) for p, c in zip(positions, colors)))
assert all(not (a & b) or a == b for i, a in enumerate(orbits) for b in orbits[:i])
old_orbits = set(orbits[:len(old)])
new_orbits = set(orbits[len(old):]) - old_orbits
for label, edges in (("old", old), ("new", new)):
    for g, (p, c) in enumerate(zip(positions, colors)):
        for i, edge in enumerate(edges):
            out = image(p, c, edge)
            selected.setdefault(out, (label, g, i))
old_count = sum(label == "old" for label, _, _ in selected.values())
new_count = len(selected) - old_count
rows = "".join(f"{edge.hex()}\t{label}\t{g}\t{i}\n"
               for edge, (label, g, i) in sorted(selected.items()))
manifest = HERE / "MultiTritSymmetrySelection.tsv"
manifest.write_text(rows)
summary = dict(
    scope="Distinct transported physical edge readings; one complete corner family per reading. "
          "Native selection, not a Lean check of this manifest. Other corner images at a shared "
          "edge reading may add states. No historical global novelty or named-slice claim.",
    frames=576, source_families=177, distinct_old_edges=old_count,
    distinct_old_edge_orbits=len(old_orbits), additional_edge_orbits=len(new_orbits),
    edge_orbit_sizes=sorted({len(o) for o in orbits}),
    additional_edges=new_count, selected_edges=len(selected),
    additional_fixed_frame_states=new_count * 11520,
    selected_fixed_frame_states=len(selected) * 11520,
    selection_sha256=hashlib.sha256(rows.encode()).hexdigest(),
    table_sha256=hashlib.sha256(Path("/private/tmp/fto-multitrit-symtables.json").read_bytes()).hexdigest(),
    source_audit_sha256=hashlib.sha256((HERE / "MultiTritSuffixAudit.json").read_bytes()).hexdigest(),
)
(HERE / "MultiTritSymmetryAudit.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2))
