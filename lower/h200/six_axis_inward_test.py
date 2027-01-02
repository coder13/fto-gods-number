"""Run from lower/h200 with python3 -B six_axis_inward_test.py on ARM64.

Small fixed-language tests of the shortest-path boundary. No shell generation.
The C++ test uses the 24 site actions active for 1089, including changing
frames and a final tie. For all four blocked axes and four frame schedules
the surviving words with one inward move are compared against independently
sorted fixed-frame words. Every possible common mask is also tested for
admissibility. These tests do not establish any actual target distance.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from six_axis_count import CASES, G, K, half, kmap, perm
from inverse_six_test import conjugate
from model import require

if __name__ == '__main__':
    _, k, _, _, _ = half(perm(CASES[1089]))
    actions = [(G.index((p, c)), *(x ^ 8 for x in conjugate(p)))
               for p, c in K if kmap(p, c) in k]
    require(len(actions) == 24, 'active site actions')
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / 'test'
        subprocess.run(['c++', '-std=c++17', '-O2', '-march=native', '-pthread',
                        Path(__file__).with_suffix('.cpp'), '-o', exe], check=True)
        subprocess.run([exe], input=''.join(' '.join(map(str, v))+'\n' for v in actions),
                       text=True, check=True)
