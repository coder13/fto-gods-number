"""Count the full-state orbit obligations of the selected two-turn routing."""
from collections import Counter
from pathlib import Path
import json
import os
import struct
import sys
import time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import group_actions
from global_checker_guard_slice_seeds import S

started = time.monotonic()
codes = struct.unpack("<369600I", (root / "center-codes.bin").read_bytes())
words = json.loads((root / "fiber-words-two.json").read_text())
rows = [tuple(map(int, line.split())) for line in
        (root / "fiber-two-move-cover.tsv").read_text().splitlines()]
assert len(rows) == 864
budgets = {}
for _, key, word, _ in rows:
    budgets[key] = min(budgets.get(key, 23), 23 - len(words[word]))
assert len(budgets) == 616
colors = ((39, 40, 42, 43), (36, 37, 38, 41))
group = group_actions()
hist = Counter()
for key, budget in budgets.items():
    ranks = (key >> 19, key & ((1 << 19) - 1))
    sites = {}
    for side, rank in enumerate(ranks):
        for i, pos in enumerate(S[side]):
            sites[pos] = colors[side][(codes[rank] >> (2*i)) & 3]
    stab = sum(all(c[sites[p[j]]] == sites[j] for j in sites) for p, c in group)
    assert stab and 576 % stab == 0
    hist[budget, stab] += 1

# Burnside is unnecessary for trivial stabilizers. For others, the coarse
# population/stabilizer lower bound and population upper bound remain valid.
population = 239500800 * 11520
lower = sum(n * ((population + stab - 1) // stab) for (_, stab), n in hist.items())
upper = len(budgets) * population
out = dict(scope="Full-state project-orbit obligations for the selected fixed-tail "
                 "two-turn routing. Distinct canonical center fibers are disjoint. "
                 "These are obligations, not states solved or a runtime estimate.",
           source_fibers=len(budgets), population_per_raw_fiber=population,
           budget_and_stabilizer_histogram={f"{b}:{s}": n for (b, s), n in sorted(hist.items())},
           orbit_count_lower_bound=lower, orbit_count_upper_bound=upper,
           seconds=time.monotonic()-started)
(root / "uniform-fiber-cover-price.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out))
