# Indexed near-family residuals

Run `python3 -B lower/h200/global_checker_index_residual.py --cutoff 193 --output NEW_DIRECTORY`
from the repository root. Output must be a new directory.

The source index is global-return-gaps.tsv. Its first field is the canonical
36-site body, second the body stabilizer order, third the raw missing corner
count at that body, and subsequent fields are least corner representatives.
The audit checks body uniqueness, stabilizers, each representative and its
reconstructed raw missing mass. It replays every listed constructive hit in
both models. The output TSV has zero-based index row and sorted corner index.

For each remaining representative, the full paired orbit has size 576 divided
by the full-state stabilizer. Dividing the sum of these masses by 12 gives
the rotation-normalized count. This includes all images of the indexed gaps,
not only corners at the listed bodies. The 193 cutoff is explicit so later
files do not silently change the result.

The frozen non-gap census is an input assumption. Other partial inventories
are not merged here. Unknown means no witness in these listed sources, and
does not establish distance >23. The output is not a global certificate.
