"""Price the universal cross-block incidence cap against measured overlap."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "results/family-wave/paired-symmetry"


def audit():
    d = json.loads((ROOT / "symmetry-accounting.json").read_text())
    a, b, size = d["A_orbit_blocks"], d["B_orbit_blocks"], d["positions_per_block"]
    measured = d["A_orbit_overlap_old"]
    # The independently computed cap is 18 per A/B block pair.
    cap = 18 * a * b
    gain = 2 * (a * size - measured)
    if gain != d["new_positions_after_full_symmetry_closure"]:
        raise ValueError("accounting disagreement")
    return dict(blocks_per_side=a, block_size=size, pair_cap=18,
                pairwise_overlap_cap=cap, measured_overlap=measured,
                gain_vs_old_inventory=gain,
                scope="Frozen symmetry inventory; the cap alone cannot price overlap with the old inventory.")


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
