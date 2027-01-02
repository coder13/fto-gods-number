"""Check the center-only census and the supplied model against native tables."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import moves, frames, group_actions
from global_checker_target_burnside import fixed_centres
from palette_census import pattern_count
m = [bytes.fromhex(s) for s in Path(__file__).with_name('model.txt').read_text().splitlines()]
assert m[:16] == list(moves)
assert set(m[16:]) == set(frames) and len(m[16:]) == 12
group = group_actions()
assert len(group) == 576
named = sum(fixed_centres(p, c) for p, c in group)
unnamed = sum(pattern_count(p) for p, c in group)
assert named % 576 == unnamed % 576 == 0
assert named // 576 == 237227020 and unnamed // 576 == 4946728
print('named center-pair orbits:', named // 576)
print('unnamed center-pair orbits:', unnamed // 576)
# A free center orbit meets the chosen center fiber in exactly one
# representative of each full-state orbit. Use the native full-state census.
import json
from math import factorial
from fractions import Fraction
log = Path(__file__).with_name('census.log').read_text().splitlines()
free = int(next(s.split()[-1] for s in log if s.startswith('free center orbits ')))
nonfree = int(next(s.split()[-1] for s in log if s.startswith('nonfree center orbits ')))
assert free + nonfree == named // 576
fiber = factorial(12) // 2 * 11520
total = sum(json.loads((Path(__file__).resolve().parents[1] /
                         'results/symmetry-census.json').read_text()
                       )['full_state_classes_by_stabilizer'].values())
classes = free * fiber
assert 0 <= total - classes <= nonfree * fiber
print('full-state classes over free center orbits:', classes)
print('full-state classes over nonfree center orbits:', total - classes)
print('free-center share of full-state classes:', float(Fraction(100 * classes, total)))
