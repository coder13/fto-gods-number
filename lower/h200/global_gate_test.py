"""Independent checks of the raw palette layers, mask product and path counts."""
from collections import Counter, deque
from operator import itemgetter
from global_gate import PALETTES, PULL, palette_graph, common, N
from model import frames, moves, rotations, step, require, allow
from run import ways


def test():
    ids,dist,_,_ = palette_graph()
    for side,sites in enumerate(PALETTES):
        turns = [itemgetter(*(sites.index(m[i]) for i in sites)) for m in moves]
        # No symmetry or precomputed transitions in this BFS.
        depth = {bytes(PULL[side](f)):0 for f in frames}
        q = deque(depth)
        while q:
            x = q.popleft()
            for t in turns:
                y = bytes(t(x))
                if y not in depth:
                    depth[y] = depth[x]+1
                    q.append(y)
        require(len(depth)==369600 and depth.keys()==ids[side].keys() and
                all(dist[ids[side][x]]==v for x,v in depth.items()),'raw layer')
    a = Counter({i*13:i%9 for i in range(1001)})
    b = Counter({i*27:i%19 for i in range(1031)})
    require(common(a,b)==sum(x*y for i,x in a.items() for j,y in b.items() if i&j),
            'subset product')
    require(all({step(p,m) for m in moves}=={step(m,p) for m in moves}
                for p in rotations),'frame conjugation')
    # A shortest word can sort commuting adjacent turns lexicographically.
    for i,p in enumerate(moves):
        for j,q in enumerate(moves):
            if not allow[i*16+j]:
                require((i%8==j%8 and (step(p,q) in moves or step(p,q)==bytes(range(60))))
                        or (i%8>j%8 and step(p,q)==step(q,p)), 'normal rule')
    counts = [1]*16
    total = 1
    for i in range(1,13):
        require(sum(counts)==ways(-1,i),'normal word count')
        total += sum(counts)
        counts = [sum(n for j,n in enumerate(counts) if allow[16*j+k]) for k in range(16)]
    require((N+total-1)//total==1068549503,'volume bound')
    print('Verified both unquotiented BFS tables, mask product and volume bound.')


if __name__=='__main__':
    test()
