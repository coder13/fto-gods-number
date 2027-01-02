"""Compare the two independent tuple upper bounds. Ratios are not coverage."""
from pathlib import Path
from fractions import Fraction
import csv,json
HERE=Path(__file__).resolve().parent
def read(name):
    with (HERE/name).open() as f:
        return {(int(r['runs']),int(r['selected_index'])):
            Fraction(int(r['upper_tuples']),int(r['population'])) for r in csv.DictReader(f)}
def main():
    old=read('selected_extended.csv');new=read('trace_pairs.csv')
    result=[]
    for k in range(1,15):
        a=[old[k,i] for i in range(24)];b=[new[k,i] for i in range(24)]
        result.append(dict(runs=k,old_min_percent=float(100*min(a)),
            old_max_percent=float(100*max(a)),trace_min_percent=float(100*min(b)),
            trace_max_percent=float(100*max(b)),
            old_slices_below_capacity=sum(x<1 for x in a),
            trace_slices_below_capacity=sum(x<1 for x in b),
            improved_slices=sum(y<x for x,y in zip(a,b))))
    return dict(rows=result,scope='Upper bounds on tuple capacity at 21 moves. Values above 100% are vacuous. No unrestricted distance exclusion.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
