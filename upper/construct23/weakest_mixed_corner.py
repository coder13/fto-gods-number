"""Price the checked corner bank at the weakest frozen single-anchor slice example.

This is one endpoint, not a slice-wide census. Exact raw-state overlap only.
"""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lower/h200"))
from model import identity, play, undo
from extend23 import check

DATA = ROOT / "lower/h200/center-fibers-audit"
SURVEY = DATA / "short-anchor-survey.json"
BANK = DATA / "corner-certificate.json.gz"
FROZEN = ROOT / "lower/h200/results/global-checker-guard-slice-witnesses.tsv.gz"
HASHES = {
    SURVEY: "f5a0f069ddf2fab2ecb864336af8e0797596c41efa5f484718301a6fc7cc2949",
    BANK: "3d775ec2b4a78e76f87546c68b512149c12b4ae8838c904c803907c31c9d6912",
}


def main():
    start = time.monotonic()
    for p, digest in HASHES.items():
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest
    rows = json.loads(SURVEY.read_text())["slices"]
    weakest = min(rows, key=lambda r: (r["states"], r["slice"]))
    ex = weakest["example"]
    x = bytes.fromhex(ex["state"])
    solution = [int(c, 16) for c in ex["solution"]]
    goal = check(x, solution, 21)
    with gzip.open(BANK, "rt") as f:
        words = json.load(f)["solutions"].values()
    with gzip.open(FROZEN, "rt") as f:
        frozen = {bytes.fromhex(line.split()[1]) for line in f}
    results, costs = {}, Counter()
    for text in sorted(words):
        w = [int(c, 16) for c in text]
        if len(w) > 15 or len(w) + len(solution) > 23:
            continue
        if play(identity, w)[24:] != identity[24:]:
            continue
        y = play(x, w)
        ans = undo(w) + solution
        assert y[24:] == x[24:] and check(y, ans, 23) == goal
        assert y not in results
        results[y] = (len(ans), "".join(format(m, "x") for m in ans))
        costs[len(ans)] += 1
    dest = HERE / "weakest_mixed_corner_receipts.tsv.gz"
    with gzip.open(dest, "wt") as f:
        for y, (cost, word) in sorted(results.items()):
            f.write(f"{y.hex()}\t{cost}\t{word}\n")
    out = dict(slice=weakest["slice"], selection="minimum states in frozen single-anchor survey",
               anchor_state=x.hex(), anchor_solution=ex["solution"], anchor_cost=len(solution),
               verified_distinct=len(results), full_cost_histogram=dict(sorted(costs.items())),
               frozen_bank_states=len(frozen), frozen_overlap=len(results.keys() & frozen),
               new_vs_frozen=len(results.keys() - frozen),
               source_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in (SURVEY, BANK, FROZEN)},
               receipts_sha256=hashlib.sha256(gzip.decompress(dest.read_bytes())).hexdigest(),
               seconds=round(time.monotonic()-start, 3),
               scope="One physical endpoint, labelled-body-fixed loops <=15, total <=23. "
                     "Native and independent geometric replay for every receipt. "
                     "Other route families and symmetry orbits are not subtracted.")
    HERE.joinpath("weakest_mixed_corner.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
