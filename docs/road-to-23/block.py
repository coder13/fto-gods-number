"""Rebuild one 933,120-position certificate from the repo's face turns.

Run with Python 3.10+ from any directory. No compiled code or GPU is needed.
The test certifies one block, not a cover of the puzzle.
"""
from array import array
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lower/h200"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "upper"))
from convert import move as physical_turn
from model import identity, moves, play, require, rotations, solved, step

B = (3, 4, 6, 7)
TURNS = B + tuple(i + 8 for i in B)
# Two actual entrances from solved. Adapted from packed entry 3243 (zero-based).
X = "F U' B BL L' R B' D' R' D B R' U'"
Y = "F U' B BL L' R' D R L R' D L' U'"
BRIDGE = "D B R B' L D' R' D' L'"


def entrance(word):
    path = [physical_turn(name) for name in word.split()]
    require(len(path) == 13, "wrong entry length")
    return play(solved, path)


def closure(generators):
    """All reachable site permutations and their one-move successors."""
    group = [identity]
    rank = {identity: 0}
    next_rows = []
    for g in group:
        row = []
        for turn in generators:
            h = step(g, turn)
            if h not in rank:
                rank[h] = len(group)
                group.append(h)
            row.append(rank[h])
        next_rows.append(row)
    return group, next_rows


def distances(start, corner_next, edge_next):
    """Each arc applies one physical face turn to both factors at once."""
    width = len(edge_next)
    depth = bytearray([255]) * (len(corner_next) * width)
    depth[start] = 0
    queue = array("I", [start])
    for i in queue:
        c, e = divmod(i, width)
        for a, b in zip(corner_next[c], edge_next[e]):
            j = a * width + b
            if depth[j] == 255:
                depth[j] = depth[i] + 1
                queue.append(j)
    require(len(queue) == len(depth), "unreachable product coordinate")
    return depth


def main():
    x, y = entrance(X), entrance(Y)
    bridge = [physical_turn(name) for name in BRIDGE.split()]
    require(play(x, bridge) == y, "entrances are not aligned")

    # Keep the coupled centre motion. Both projections act on disjoint sites.
    edge_sites = set(range(24, 36)) | {36 + 3*f + i for f in B for i in range(3)}
    edge_turns, corner_turns = [], []
    for m in TURNS:
        edge = bytes(moves[m][i] if i in edge_sites else i for i in identity)
        corner = bytes(i if i in edge_sites else moves[m][i] for i in identity)
        require(step(corner, edge) == step(edge, corner) == moves[m], "factorization")
        edge_turns.append(edge)
        corner_turns.append(corner)
    corners, cn = closure(corner_turns)
    edges, en = closure(edge_turns)
    require((len(corners), len(edges)) == (11520, 81), "factor sizes")

    # Distinct edge effects stay distinct modulo the twelve site rotations.
    # With the edge fixed the visible corners distinguish the other factor.
    edge_rows = {step(step(x, t), r)[24:36] for t in edges for r in rotations}
    require(len(edge_rows) == 81 * 12, "edge and rotation collision")
    require(len({step(x, c)[:24] for c in corners}) == 11520, "corner collision")

    first = distances(0, cn, en)
    c = e = 0
    for move in bridge:
        j = TURNS.index(move)
        c, e = cn[c][j], en[e][j]
    second = distances(c * 81 + e, cn, en)
    require(Counter(first) == Counter(second), "distance distributions disagree")
    require(max(first) == 11, "unexpected checkerboard diameter")
    print("Entry 1:", X)
    print("Entry 2:", Y)
    for length in (12, 13, 14, 15):
        print(f"Misses after a {length}-turn entry: "
              f"{sum(d > 23-length for d in first):,}")
    a = {i for i, d in enumerate(first) if d > 10}
    b = {i for i, d in enumerate(second) if d > 10}
    require(len(a) == len(b) == 32 and not (a & b), "shared gap")
    print(f"Shared misses: {len(a & b)}. Covered within 23: {len(first):,}.")

    # The bridge d gives a common miss precisely when x = d y for misses
    # x and y at the identity. Tabulate the 32^2 possible differences.
    misses = [step(corners[i // 81], edges[i % 81]) for i in a]
    inverses = [bytes(y.index(j) for j in identity) for y in misses]
    unsafe = {step(x, inv) for x in misses for inv in inverses}
    require(len(unsafe) == 145 and play(identity, bridge) not in unsafe, "offsets")
    by_edge = Counter(i % 81 for i, d in enumerate(first) if d > 9)
    pairs = sum(n*n for n in by_edge.values())
    require(sum(by_edge.values()) == 2489 and pairs == 109125, "radius-nine pairs")
    print(f"Unsafe offsets at 10 turns: {len(unsafe)}. "
          f"Edge-matched miss pairs at 9 turns: {pairs:,}.")


if __name__ == "__main__":
    main()
