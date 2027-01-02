"""Tighten the alternating-run bound with cyclic fibres for length-three middles."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from global_checker_cells import HIST, TOTAL
from global_checker_cross import swap_check
from global_checker_triples_capacity import conv, middle_layers
from global_checker_route import A, B
from family_wave_mixed_incidence_verify import mul
from model import require


def small_control(hist):
    # Independently enumerate all affordable labelled products through six
    # turns for each fixed middle. The fibre count is an upper bound.
    left, right = middle_layers(A, 2), middle_layers(B, 3)
    exact = [0]*7
    for b in right[3]:
        products = {}
        for i in (1, 2):
            for j in (1, 2):
                if i+j+3 > 6:
                    continue
                for a in left[i]:
                    ab = mul(a,b)
                    for c in left[j]:
                        p = mul(ab,c)
                        products[p] = min(products.get(p, 99), i+j+3)
        for d in products.values():
            exact[d] += 1
    for d in (5, 6):
        require(sum(exact[:d+1]) <= sum(hist[:d+1]), 'small product bound')
    return exact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--two-report', type=Path,
                        help='Saved output of global_checker_two_middle.py')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    start = perf_counter()
    swap_check()
    if args.two_report:
        two = json.loads(args.two_report.read_text())
    else:
        two = json.loads(subprocess.run(
            ['python3','-B',str(Path(__file__).with_name('global_checker_two_middle.py'))],
            capture_output=True, text=True, check=True).stdout)
    fixed2 = list(map(int,two['fixed_middle_histogram']))
    with tempfile.TemporaryDirectory() as temp:
        exe = Path(temp)/'count'
        subprocess.run(['c++','-O3','-std=c++17',
                        str(Path(__file__).with_suffix('.cpp')),'-o',str(exe)],check=True)
        from model import moves
        output = subprocess.run([exe], input='\n'.join(' '.join(map(str,m)) for m in moves),
                                capture_output=True,text=True,check=True).stdout.splitlines()
    orders = output[0].split()[1:]
    require(sum(int(v.split(':')[1]) for v in orders)==HIST[3], 'middle count')
    fixed3 = list(map(int,output[1].split()[1:]))
    require(len(fixed3)==24, 'histogram')
    control = small_control(fixed3)
    one = [0]+HIST[1:]
    outer = conv(one,one,23)
    raw = conv(outer,one,23)
    reduced = raw[:]
    for length, fixed in ((2,fixed2),(3,fixed3)):
        for d in range(length,24):
            reduced[d] += fixed[d]-HIST[length]*outer[d-length]
    require(all(0<=a<=b for a,b in zip(reduced,raw)), 'triple bound')
    rows = []
    cumulative = 1
    for runs in range(1,7):
        poly = [1]+[0]*23
        for _ in range(runs//3):
            poly = conv(poly,reduced,23)
        for _ in range(runs%3):
            poly = conv(poly,one,23)
        cumulative += 2*sum(poly)
        rows.append(dict(runs=runs,bound=str(cumulative),fraction=cumulative/TOTAL))
    report = dict(orders=orders, fixed_three_middle_histogram=list(map(str,fixed3)),
                  exact_small_fixed_middle_histogram=control,rows=rows,
                  seconds=perf_counter()-start,
                  scope='Upper bound for at most six nonempty alternating runs. '
                        'Only middles of length two and three receive fibre corrections. '
                        'Distinct cyclic orbits can still yield the same product.')
    out=json.dumps(report,indent=2)+'\n'
    if args.output:
        with args.output.open('x') as f:f.write(out)
    print(out,end='')


if __name__=='__main__':main()
