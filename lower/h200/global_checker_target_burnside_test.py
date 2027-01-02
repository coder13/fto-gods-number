"""Cross-check cycle counts against brute force and prior centre census."""
from itertools import permutations
from random import Random

from global_checker_target_burnside import fixed_centres, fixed_even
from model import parity, require
from symmetry_census import GROUP, centres, mul


def main():
    rng=Random(230032)
    cases=0
    for n in range(2,8):
        rows=list(permutations(range(n)))
        even=[x for x in rows if parity(x)==0]
        for _ in range(24):
            p=rng.choice(rows);c=rng.choice(rows)
            brute=sum(all(x[i]==c[x[p[i]]] for i in range(n)) for x in even)
            require(fixed_even(p,c)==brute,'edge brute force')
            cases+=1
    for i,(p,c) in enumerate(GROUP):
        k={0};j=i
        while j not in k:k.add(j);j=mul(j,i)
        require(fixed_centres(p,c)==centres(frozenset(k)),'independent centre census')
    print(f'{cases} brute edge cases and all 576 centre counts passed.')


if __name__=='__main__':main()
