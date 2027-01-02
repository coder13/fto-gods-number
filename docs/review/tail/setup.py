import sys, pathlib,struct
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent/'family-here'))
from prepare import *
from model import allow
from itertools import product
def jobs():
    for name,target,budget in list(targets())[:2]:
        yield name,target,budget,(),2
        for a in range(16):
            yield name,target,budget,(a,),int(a%8 in B)
    for name,target,budget in list(targets())[:2]:
        for a,b in product(range(16),repeat=2):
            if allow[16*a+b]:
                yield name,target,budget,(a,b),int(a%8 in B)
def emit(cases):
    with open("edges.dat","wb") as out:
        E = [End(A),End(B)]
        for e in E:
            for i,p in enumerate(e.trit):
                out.write(bytes(x-24 for x in p[24:36]))
                out.write(bytes([min(e.depth[i::81])]))
        for rot in rotations:
            out.write(bytes(x-24 for x in rot[24:36]))
            for f in range(8):
                assert (moves.index(step(inv(rot),step(moves[f],rot)))%8 in A)==(f in A)
        out.write(struct.pack("<I",len(cases)))
        for name,target,cap,w,side in cases:
            parent=play(target,undo(w))
            out.write(bytes([side])+bytes(x-24 for x in parent[24:36])+bytes([cap-len(w)]))
            for rot in rotations:
                y=step(parent,inv(rot))
                for s in range(2):out.write(pal(y,s))
if __name__=='__main__':emit(list(jobs()))
