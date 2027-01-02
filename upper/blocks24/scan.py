"""Compute the projected block closures of short, mixed generators."""
import itertools
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'lower/h200'))
from model import identity, step, moves, solved, play, require

A=(0,1,2,5)
B=(3,4,6,7)
def triples(indices):
    out=[]
    for j in A:
        perm=moves[j]
        x=min(k for k in indices if perm[k]!=k)
        out.extend([x,perm[x],perm[perm[x]]])
    require(len(set(out))==12,'triple overlap')
    return out

def pairing():
    indices=[36+3*f+k for f in B for k in range(3)]
    options=set()
    for y in indices[1:]:
        pairs={tuple(sorted([indices[0],y]))}
        prev=None
        while prev!=pairs and len(pairs)<=6:
            prev=pairs
            pairs=prev|{tuple(sorted([moves[j][x],moves[j][y]])) for x,y in prev for j in A}
        if len(pairs)==6 and len({x for pair in pairs for x in pair})==12:
            options.add(tuple(sorted(pairs)))
    require(len(options)==1,'ambiguous B pairing')
    return list(itertools.chain.from_iterable(options.pop()))

ORDER=triples(range(24,36))+triples([36+3*f+k for f in A for k in range(3)])+pairing()
def project(p):
    return bytes(ORDER.index(p[i]) for i in ORDER)
M=list(map(project,moves))
OPP=[]
for i in range(8):
    j,=[k for k in range(8) if i!=k and step(moves[i],moves[k])==step(moves[k],moves[i])]
    OPP.append(j)

def scan(exe,depth):
    data=b''.join(M)+' '.join(map(str,OPP)).encode()
    return subprocess.check_output([exe,str(depth)],input=data).decode()

if __name__=='__main__':
    print(scan(sys.argv[1],int(sys.argv[2])),end='')
