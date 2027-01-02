"""Audit every exceptional edge grid, including the fixed choices in the router."""
from collections import Counter
import json
from time import perf_counter

from global_checker_cells import ROOT
from global_checker_limits import BITS, Router, image, inverse, require, summary, times
from global_checker_strata import census, exceptional, labels, lift


def test_routes():
    r = Router()
    home = labels(*r.patterns)
    cases = [lift(p,q,home) for p,q in sorted(exceptional(r.bad))]
    require(len(cases)==len(set(cases))==121641,'grid lifts')
    for all_orders,orders in [(False,('AB','BA')),(True,BITS)]:
        start = perf_counter()
        fast = [r.first(e,all_orders) for e in cases]
        seconds = perf_counter()-start
        start = perf_counter()
        for e,(path,order) in zip(cases,fast):
            full = r.setups(e,orders)
            require((path,order) in full,'lost shortest route')
        baseline = perf_counter()-start
        # Replay the setup against the independent partition test.
        for e,(path,order) in zip(cases,fast):
            for m in path:
                e = times(e,r.shifts[m])
            i,j = divmod(BITS.index(order),2)
            require(image(r.patterns[i],inverse(e)) not in r.bad[j],'bad alignment')
        h = Counter(len(path) for path,_ in fast)
        require(h==({0:121449,1:192} if all_orders else {1:121640,2:1}),'distances')
        print(orders,len(cases),'first',round(seconds,4),'all shortest',round(baseline,4),
              'counts',sorted(h.items()),flush=True)
    for e in [b'',bytes(12),bytes([1,0,*range(2,12)])]:
        for f in (r.first,r.setups):
            try:
                f(e)
            except ValueError as err:
                require(str(err)=='even edges required','wrong rejection')
            else:
                raise ValueError('invalid edge row accepted')


def main():
    require(summary(direct=True)==json.loads((ROOT/'global-checker-limits.json').read_text()),
            'limit report')
    require(census()==json.loads((ROOT/'global-checker-strata.json').read_text()),'ledger report')
    test_routes()
    print('all checks passed')


if __name__=='__main__':
    main()
