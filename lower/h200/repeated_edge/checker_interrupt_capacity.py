"""Capacity bound for a checkerboard route with one opposite-side interruption."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from model import require
from global_checker_cells import HIST, histogram
from global_checker_route import B
from global_checker_interrupt_coloured import short_control, run as native_counter
from checker_weighted_capacity import prefix_counts

N = 31408133379194880000000
SOURCE = HERE.parent / 'results/global-checker-interrupt-coloured.json'


def calculate(recheck=False):
    raw = SOURCE.read_bytes()
    source = json.loads(raw)
    caps = source['suffix_union_caps'][:]
    require(len(caps) == 12 and caps[:5] == short_control(), 'short coloured control')
    require(all(a <= b for a,b in zip(caps,caps[1:])), 'native monotonicity')
    if recheck:
        require(native_counter()['suffix_union_caps'] == caps, 'native rerun')
    # Rebuild H using physical permutations, including its distance histogram.
    h = histogram(B)
    require(list(map(sum,zip(*h)))[:len(HIST)] == HIST and sum(HIST)==933120,
            'physical subgroup histogram')
    # S_n is the coloured endpoint set for H* (a in A)? H* at cost <= n.
    # A final H turn extends S_n in <=8 ways. A final A turn can only
    # follow H-only. For the second bound count labelled shell products,
    # which may coincide as coloured endpoints.
    methods = ['native-coloured'] * len(caps)
    for n in range(len(caps),24):
        shell_product = sum(x*y for i,x in enumerate(HIST)
                            for j,y in enumerate(HIST) if i+j <= n-1)
        convolution = sum(HIST[:n+1]) + 8*shell_product
        recurrence = 8*caps[-1] + 8*933120
        caps.append(min(convolution,recurrence))
        methods.append('labelled-convolution' if convolution < recurrence else 'last-turn')
    prefixes, states = prefix_counts(12)
    rows = []
    for d in range(8,13):
        # Move the leading H turns of the arbitrary part into H*.
        # The remainder starts on the opposite side, or is empty.
        terms = [prefixes[i]*caps[23-i] for i in range(d+1)]
        upper = 2*sum(terms)
        rows.append(dict(setup_limit=d, upper=str(upper), fraction=upper/N))
    return dict(source_sha256=hashlib.sha256(raw).hexdigest(),
                native_rechecked=recheck, subgroup_histogram=HIST,
                suffix_caps=list(map(str,caps)), cap_methods=methods,
                prefix_counts=list(map(str,prefixes)), automaton_states=states,
                population=str(N), bounds=rows,
                scope='Native upper bounds for H* A? H* followed by <=d arbitrary turns, '
                      'total length <=23, both checkerboards. No overlap subtracted. '
                      'Not a coverage certificate or a formal proof.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    p.add_argument('--recheck-native', action='store_true',
                   help='repeat the expensive coloured enumeration')
    a=p.parse_args()
    result=calculate(a.recheck_native)
    with a.output.open('x') as f:
        json.dump(result,f,indent=2)
        f.write('\n')
    print(json.dumps(result['bounds'],indent=2))


if __name__ == '__main__':
    main()
