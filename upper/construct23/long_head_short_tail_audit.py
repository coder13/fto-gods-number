"""Native finite supply counts; no Cartesian-product traversal."""
from itertools import product
from random import Random
from physical_tail_match import Shell, TIPS, solved, play, SHIFT

BMAP = dict(zip(SHIFT, (3, 4, 7, 6, 11, 12, 15, 14)))
EDGES = tuple(range(24, 36))


def main():
    shell = Shell()
    cores = [c for c in range(11520) if shell.hit(c, 0, 10)]
    signatures = {tuple(solved[TIPS[2][(shell.rows[c] >> (4*i)) & 15]]
                        for i in range(12)) for c in cores}
    middle = {tuple(play(solved, w)[i] for i in EDGES)
              for n in range(4) for w in product(range(16), repeat=n)}
    assert len(cores) == len(signatures) == 11520
    assert len(middle) == 1585
    rng = Random(950)
    for _ in range(32):
        a, b = rng.sample(cores, 2)
        u = shell.witness(a, 0, 10)
        w = tuple(BMAP[m] for m in shell.witness(b, 0, 10))
        v = tuple(rng.randrange(16) for _ in range(3))
        su, sw = play(solved, u), play(solved, w)
        assert tuple(su[i] for i in EDGES) == tuple(solved[i] for i in EDGES)
        for i in EDGES + TIPS[2]:
            assert sw[i] == solved[i]
        target = play(solved, u + v + w)
        assert len(u + v + w) <= 23
        assert len(target) == 60
    print("short zero-trit core indices:", len(cores))
    print("distinct visible center signatures:", len(signatures))
    print("unrestricted <=3 middle edge signatures:", len(middle))
    print("framed product:", len(cores) * len(signatures) * len(middle))
    print("physical controls:", 32)
    print("No full-slice or global novelty claim.")


if __name__ == "__main__":
    main()
