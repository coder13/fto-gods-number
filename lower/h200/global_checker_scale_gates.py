"""Exact scale gates for the frozen conditional checkerboard guarantee."""
from pathlib import Path
from fractions import Fraction
import json

report = json.loads(Path("results/global-checker-line-bundle.json").read_text())
rotation_total = 31_408_133_379_194_880_000_000
symmetry_total = 654_336_112_126_691_174_304
free_edges = 414_834
per_free_edge = 369_600**2 * 11_520
free_mass = free_edges * per_free_edge
# Full symmetry orbits can have stabilizers. Do not convert rotation
# classes to full orbits by dividing by 48.
assert rotation_total <= 48 * symmetry_total
assert free_mass == 652_815_937_260_748_800_000
bound = report["plus_nonfree"]
assert 0 < bound < rotation_total
for fraction in (Fraction(1, 10), Fraction(1, 2), Fraction(1)):
    target = rotation_total * fraction
    assert target.denominator == 1
    target = int(target)
    edges = fraction * symmetry_total / per_free_edge
    minimum = -(-edges.numerator // edges.denominator)
    print(json.dumps({
        "target_fraction": str(fraction),
        "rotation_classes": target,
        "additional_over_conditional_bound": max(0, target - bound),
        "multiple_of_conditional_bound": float(Fraction(target, bound)),
        "equivalent_complete_free_edges_ceiling": minimum,
        "fraction_of_free_edge_mass": float(fraction * symmetry_total / free_mass),
        "rotation_classes_per_second_in_720h": float(Fraction(target, 720 * 3600)),
    }, sort_keys=True))
