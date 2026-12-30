"""Independent first-stage experiment inspired by TNoodle's FtoCubie.g1PackEdges.
Use the native model. Each edge triple is ordered cyclically, centres are unordered.
"""
from collections import Counter, deque
from itertools import combinations, permutations
from convert import apply, initial, move, rows, native, facepairs

def inverse(p):
    return [p.index(i) for i in range(len(p))]

def canonical(e):
    a,b,c=e
    return min((a,b,c),(b,c,a),(c,a,b))

def edge_set(f):
    return tuple(24+i for i,p in enumerate(facepairs) if native.index(f) in p)

def centres(f):
    return (36+f*3,37+f*3,38+f*3)

moves = list(map(inverse, rows[:16]))
frames = list(map(inverse, rows[16:]))

class Block:
    def __init__(self, f):
        self.colors = sorted({(p[centres(f)[0]]-36)//3 for p in frames})
        self.slots = tuple(k for g in self.colors for k in centres(g))
        self.cs = {t:i for i,t in enumerate(combinations(self.slots,3))}
        self.es = {t:i for i,t in enumerate(t for t in permutations(range(24,36),3) if t[0]==min(t))}
        self.cmove = [[self.cs[tuple(sorted(p[i] for i in t))] for p in moves] for t in self.cs]
        self.emove = [[self.es[canonical(p[i] for i in t)] for p in moves] for t in self.es]
        self.ce, self.ee = [], []
        for g in self.colors:
            p=next(p for p in frames if p[centres(f)[0]] in centres(g))
            self.ce.append(self.cs[centres(g)])
            self.ee.append(self.es[canonical(p[i] for i in edge_set(f))])
        self.seed = list(zip(self.ce,self.ee))
        assert len(self.cs)==220 and len(self.es)==440 and len(self.seed)==4
    def bfs(self, seeds):
        d=bytearray([255])*96800
        q=deque()
        for c,e in seeds:
            d[440*c+e]=0
            q.append((c,e))
        while q:
            c,e=q.popleft()
            nd=d[440*c+e]+1
            for a,b in zip(self.cmove[c],self.emove[e]):
                i=a*440+b
                if d[i]==255:
                    d[i]=nd
                    q.append((a,b))
        assert 255 not in d
        return d

if __name__=="__main__":
    for f in (2,3):
        block=Block(f)
        for n in (1,4):
            dist=block.bfs(block.seed[:n])
            print("face",f,"targets",n,"hist",sorted(Counter(dist).items()))

def scores(p):
    result={}
    for f in (2,3):
        t=Block(f)
        d=t.bfs(t.seed)
        for g,e in zip(t.colors,t.ee):
            centers=tuple(i for i in t.slots if p[i]==36+g)
            home=list(t.es)[e]
            edges=canonical(p.index(i) for i in home)
            result[g]=d[t.cs[centers]*440+t.es[edges]]
    return result

if __name__ == "__main__":
    s=initial
    w="F' BR' B R D R U' BR' R B' U R BR F B' U L R L' B L R' L R'"
    for m in reversed(w.split()):
        s=apply(s,rows[move(m)^8])
    lengths=scores(s)
    for m in w.split():
        s=apply(s,rows[move(m)])
    assert s==initial

    assert list(lengths.values())==[7]*8
    print("legal witness",lengths,"solution in physical notation",w)
