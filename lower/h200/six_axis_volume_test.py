"""Check the grouped count, the direct construction and the census arithmetic."""
import argparse
from math import factorial
from pathlib import Path
import subprocess
import sys

def require(value, why):
    if not value:
        raise ValueError(why)

def run(n, grouped):
    cmd = [sys.executable, '-B', str(Path(__file__).with_name('six_axis_volume.py')), '--depth', str(n)]
    if grouped:
        cmd += ['--mass', '--rotate']
    text = subprocess.check_output(cmd, text=True)
    print(text, end='')
    require('direct distinct 163305 ' in text, 'physical control')
    if grouped:
        checks = 'pair checks 24 nonempty 12' if n == 7 else 'pair checks 18 nonempty 8'
        require(checks in text, 'relative collision control')
    positions, bodies = [], []
    for line in text.splitlines():
        if line.startswith('depth '):
            seq = positions
        elif line.startswith('body depth '):
            seq = bodies
        else:
            continue
        tokens = line.split()
        require(int(tokens[tokens.index('depth')+1]) == len(seq), 'skipped level')
        quantity = 'bodies' if seq is bodies else 'added'
        added = int(tokens[tokens.index(quantity)+1])
        total = int(tokens[tokens.index('cumulative')+1])
        require(total == added + (seq[-1] if seq else 0), 'level sum')
        seq.append(total)
    require(len(positions) == n+1 and len(bodies) == (n+1 if grouped else 0), 'depth')
    return positions, bodies

def census(x, b):
    sizes = factorial(12)//2 * (factorial(12)//(factorial(3)**4))**2 // 12
    classes = 56_800_010_473_823_856  # BODY_CENSUS.md
    minimum = (b+47)//48
    require(b <= x <= sizes*11_520 and b <= sizes, 'population')
    print(f'position fraction at least {x}/{sizes*11_520} ({100*x/(sizes*11_520):.9f}%)')
    print(f'body fraction at least {b}/{sizes} ({100*b/sizes:.9f}%)')
    print(f'body classes at least {minimum}/{classes} ({100*minimum/classes:.9f}%)')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true')
    args = parser.parse_args()
    direct, _ = run(5 if args.full else 3, False)
    grouped, bodies = run(7 if args.full else 3, True)
    require(direct[-1] == (80_224_880_523_795_059 if args.full else 540_538_498_754_304), 'direct regression')
    require((grouped[-1], bodies[-1]) == (
        (10_021_778_012_440_981_319, 1_651_119_893_793_388_035)
        if args.full else (540_538_498_461_696, 363_087_232_424_256)), 'mass regression')
    require(all(g <= d for g, d in zip(grouped, direct)), 'comparison to recorded direct count')
    census(grouped[-1], bodies[-1])

if __name__ == '__main__':
    main()
