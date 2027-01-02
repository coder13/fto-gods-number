"""Recover both checkerboard ends from a target and a proposed middle scramble."""
import argparse
from array import array
from collections import Counter
from operator import itemgetter

from extend23 import check, inverse, rename
from global_checker_cells import HIST
from model import identity, moves, play, require, rotations, solved, step, undo
from run import fmt, parse

A = (0,1,2,5)
B = (3,4,6,7)
B_SITES = tuple(i for f in B for i in range(36+3*f,39+3*f))
EDGES = slice(24,36)


def factor(generators, sites):
    """Project moves to disjoint supports. Keep full 60-site permutations."""
    restricted = [bytes(moves[m][i] if i in sites else i for i in identity)
                  for m in generators]
    group = [identity]
    rank = {identity: 0}
    arcs = []
    for p in group:
        row = []
        for move in restricted:
            q = step(p, move)
            if q not in rank:
                rank[q] = len(group)
                group.append(q)
            row.append(rank[q])
        arcs.append(row)
    return group, arcs


class End:
    def __init__(self, faces):
        self.moves = [m for f in faces for m in (f,f+8)]
        support = set(range(24,36)) | {36+3*f+i for f in faces for i in range(3)}
        self.trit, edges = factor(self.moves, support)
        self.core, corners = factor(self.moves, set(identity)-support)
        require((len(self.core),len(self.trit)) == (11520,81), 'action factors')
        for j,m in enumerate(self.moves):
            require(step(self.core[corners[0][j]], self.trit[edges[0][j]]) == moves[m],
                    'factor product')
        self.corner = {p[:24]:i for i,p in enumerate(self.core)}
        self.visible = {step(solved,p)[:24]:i for i,p in enumerate(self.core)}
        require(len(self.corner) == len(self.visible) == 11520, 'corner uniqueness')
        self.depth = bytearray([255])*933120
        self.depth[0] = 0
        self.parent = array('I',[0])*933120
        self.via = bytearray(933120)
        q = array('I',[0])
        for x in q:
            c,a = divmod(x,81)
            for j,(v,w) in enumerate(zip(corners[c],edges[a])):
                y = 81*v+w
                if self.depth[y] == 255:
                    self.depth[y] = self.depth[x]+1
                    self.via[y] = self.moves[j]
                    self.parent[y] = x
                    q.append(y)
        require(Counter(self.depth) == dict(enumerate(HIST)), 'distance histogram')

    def path(self, x):
        v = []
        while x:
            v.append(self.via[x])
            x = self.parent[x]
        return v[::-1]


class Route:
    def __init__(self):
        self.left, self.right = End(A), End(B)
        self.source = {itemgetter(*B_SITES)(step(solved,p)):i
                       for i,p in enumerate(self.left.core)}
        require(len(self.source) == 11520, 'visible B rows')
        self.frames = []
        for b,t in enumerate(self.right.trit):
            for r in rotations:
                p = step(t,r)
                self.frames.append((b,r,p,inverse(p)))
        require(len({p[EDGES] for _,_,p,_ in self.frames}) == 972, 'right alignments')

    def block(self, state):
        """A 36-byte identifier. Works also at nonfree double edge alignments."""
        _,_,p,_ = min(self.frames, key=lambda f: itemgetter(*f[2][EDGES])(state))
        y = step(state,p)
        c = self.right.visible[y[:24]]
        row = step(y,inverse(self.right.core[c]))
        require(row[:24] == solved[:24], 'corner normalization')
        return row[24:]

    def solutions(self, state, middle, budget=23):
        """Enumerate all edge matches, including ties. Yield checked solutions only."""
        m = play(identity,middle)
        back = inverse(m)
        left = {step(t,m)[EDGES]:a for a,t in enumerate(self.left.trit)}
        require(len(left) == 81, 'left alignments')
        for b,r,_,unframe in self.frames:
            y = step(state,unframe)
            a = left.get(y[EDGES])
            if a is None:
                continue
            c = self.source.get(itemgetter(*B_SITES)(step(y,back)))
            if c is None:
                continue
            # The right corner factor leaves B alone. Once B has
            # identified c, the visible corners determine d uniquely.
            goal = self.right.core[self.right.visible[y[:24]]]
            d = self.right.corner[step(inverse(step(self.left.core[c],m)),goal)[:24]]
            i,j = c*81+a,d*81+b
            if self.left.depth[i]+len(middle)+self.right.depth[j] > budget:
                continue
            start = self.left.path(i)+list(middle)
            path = start+self.right.path(j)
            if step(play(solved,path),r) != state:
                continue  # The remaining A colours must agree as well.
            solution = rename(r,undo(path))
            require(check(state,solution,budget) == step(solved,r), 'replay frame')
            yield solution, start


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('state', help='120 native hex digits')
    parser.add_argument('middle', help='native hex moves, or - for empty')
    args = parser.parse_args()
    state = bytes.fromhex(args.state)
    require(len(state)==60, 'state length')
    route = Route()
    print('block',route.block(state).hex())
    rows = list(route.solutions(state,parse(args.middle)))
    for solution,start in rows:
        print('solution',fmt(solution),'entry',fmt(start))
    if not rows:
        print('No match for this middle. Other solutions remain possible.')
