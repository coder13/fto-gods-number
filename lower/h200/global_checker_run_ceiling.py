"""Upper bound on 23-turn paths with at most k alternating checkerboard runs."""
import json
from global_checker_cells import histogram, TOTAL, HIST
from global_checker_route import A, B
from global_checker_cross import swap_check
from model import require


def count(hist, budget=23, runs=6):
    # Each nonempty run is replaced by its shortest representative in H.
    # The coefficients count tuples of subgroup elements, not puzzle states.
    row=[1]+[0]*budget
    result=[]
    for _ in range(runs):
        row=[sum(row[d-j]*hist[j] for j in range(1,min(d,len(hist)-1)+1))
             for d in range(budget+1)]
        result.append(2*sum(row))
    return result


def main():
    for side in (A,B):
        require(list(map(sum,zip(*histogram(side))))==HIST,'side histogram')
    swap_check()
    exact=count(HIST)
    cumulative=1
    rows=[]
    for k,n in enumerate(exact,1):
        cumulative+=n
        rows.append(dict(runs=k,exact_tuple_bound=str(n),
                         at_most_bound=str(cumulative),fraction=cumulative/TOTAL))
    out=dict(budget=23,histogram=HIST,positions=str(TOTAL),rows=rows,
             scope='Upper bounds by products of shortest nonempty checkerboard runs; ignores overlap.')
    print(json.dumps(out,indent=2))
    from pathlib import Path
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
