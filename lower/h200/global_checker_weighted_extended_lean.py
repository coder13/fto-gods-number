"""Generate the prefix4 incremental certificates with stable module names."""
import argparse
from pathlib import Path
from global_checker_weighted_lean import generate, closure

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('receipts','audit','output','closure'):p.add_argument(name,type=Path)
    a=p.parse_args()
    source=generate(a.receipts,a.audit).replace('WeightedConcrete','WeightedExtendedConcrete')
    closed=closure(source).replace('WeightedConcrete','WeightedExtendedConcrete').replace(
        'WeightedClosure','WeightedExtendedClosure')
    with a.output.open('x') as f:f.write(source)
    with a.closure.open('x') as f:f.write(closed)
