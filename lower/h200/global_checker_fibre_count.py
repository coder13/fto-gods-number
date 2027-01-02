"""Convolve the audited edge-fibre union with the fixed-edge and corner banks."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE / "results/edge-fibre-v1"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    if a.output.exists():
        raise ValueError("fresh output required")
    u = json.loads((HERE / "results/nested-factors-v1/edge-hist.json").read_text())
    v = json.loads((D / "union56.json").read_text())
    f = json.loads((D / "fibre56.json").read_text())
    def require(ok):
        if not ok:
            raise ValueError("count mismatch")
    require(u["states"] == sum(u["histogram"]) == 239500800)
    require(f["physical_replays"] == f["distinct"] == v["second"])
    require(v["first"] + v["second"] - v["overlap"] == v["distinct"] == sum(v["hist"]))
    costs = Counter()
    for i, ni in enumerate(u["histogram"]):
        for j, nj in enumerate(v["hist"]):
            for k, nk in ((0, 1), (9, 16), (18, 208)):
                if i+j+k <= 23:
                    costs[i+j+k] += ni*nj*nk
    n = sum(costs.values())
    result = dict(fixed_frame_states=n, minimum_symmetry_classes=(n+575)//576,
                  cost_histogram=[costs[i] for i in range(24)],
                  scope="Constructive ordered product with one middle witness per center pair. "
                        "Different chosen middle witnesses may move corners; no additive union "
                        "with the earlier nested product is asserted. Native histograms and "
                        "replays are computational inputs, not a full Lean census.",
                  input_sha256={str(p.relative_to(HERE)): sha256(p.read_bytes()).hexdigest()
                                for p in (D/"union56.json", D/"fibre56.json",
                                          HERE/"results/nested-factors-v1/edge-hist.json")})
    a.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
