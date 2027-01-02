"""Bounded one-exit pilot on the two cheapest all-trit controls.

The result is a native edge selection. MultiTritPriced proves the physical
cost and injectivity conditional on separation of the selected signatures.
"""
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
positions, colors = json.loads(Path("/private/tmp/fto-multitrit-symtables.json").read_text())
move_positions = json.loads(Path("/private/tmp/fto-multitrit-moves.json").read_text())
assert all(sorted(p) == list(range(24,36)) for p in move_positions)
audit = json.loads((here / "MultiTritSuffixAudit.json").read_text())
controls = [(i, row) for i, row in enumerate(audit["controls"]) if row["turn_bound"] == 17]
assert len(controls) == 2
previous = {bytes.fromhex(line.split()[0]) for line in
            (here / "MultiTritSymmetrySelection.tsv").read_text().splitlines()}
selected = {}
for i, row in controls:
    base = bytes.fromhex(row["edge_hex"])
    for g, (p, c) in enumerate(zip(positions, colors)):
        placed = bytes(c[base[j-24]] for j in p)
        for m, mp in enumerate(move_positions):
            end = bytes(placed[j-24] for j in mp)
            if end not in previous:
                selected.setdefault(end, (g, i, m))
rows = "".join(f"{e.hex()}\t{g}\t{i}\t{m}\t18\n"
               for e, (g,i,m) in sorted(selected.items()))
(here / "MultiTritOneExitSelection.tsv").write_text(rows)
summary = dict(
    scope="One charged move after paired transport of two cost-17 families. "
          "Distinct physical edge readings outside the previous selected edge bank. "
          "No historical/global novelty claim; selection is native.",
    source_controls=[i for i,_ in controls], candidate_routes=len(controls)*576*16,
    extra_edge_readings=len(selected), extra_fixed_frame_states=len(selected)*11520,
    price=18, selection_sha256=hashlib.sha256(rows.encode()).hexdigest(),
    previous_selection_sha256=hashlib.sha256(
        (here / "MultiTritSymmetrySelection.tsv").read_bytes()).hexdigest())
(here / "MultiTritOneExitAudit.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2))
