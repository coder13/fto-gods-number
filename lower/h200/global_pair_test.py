"""Differential check of the inverse scramble schedule, all frames and unfiltered moves."""
from functools import cache
from itertools import product
from model import group_actions, play, solved, step, frames, identity, undo, require
from prefix23 import words
from six_inverse_count import inverse
from run import ways


@cache
def edge_key(e):
    return min(bytes(c[e[j-24]+24]-24 for j in p[24:36]) for p,c in group_actions()
               if c[e[p[24]-24]+24]==24)


def edge(x):
    return bytes(t-24 for t in x[24:36])


def test(depth=3):
    group=group_actions()
    pure=[c for p,c in group if p==identity]
    require({step(c,solved) for c in pure}==set(frames),'frame relabelling')
    edges={(bytes(v-24 for v in c[24:36]),bytes(v-24 for v in p[24:36])) for p,c in group}
    require(len(edges)==576 and all((inverse(b),inverse(a)) in edges for a,b in edges),
            'inversion fails to descend to edge classes')
    all_rows=set()
    both=set()
    one=set()
    for n in range(depth+1):
        for u in product(range(16),repeat=n):
            all_rows.update(play(f,u) for f in frames)
        count=0
        for w in words(n):
            count+=1
            x=play(solved,w)
            y=play(solved,undo(w))
            require(edge(y)==inverse(edge(x)),'wrong edge direction')
            if edge_key(edge(x))>edge_key(edge(y)):
                continue
            for c in pure:
                f=step(c,solved)
                z=step(c,x)
                t=step(c,y)
                require(play(z,undo(w))==f and play(t,w)==f,'reversed goal')
                both.update((z,t))
                one.add(z)
        require(count==ways(-1,n),'normal count')
    require(all_rows==both,'lost endpoint')
    print('depth',depth,'both',len(both),'one',len(one),'unrestricted',len(all_rows))


if __name__=='__main__':test(4)
