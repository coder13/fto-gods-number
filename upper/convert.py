"""Translate physical stickers and solver words to the native 60-site pullback convention."""
from pathlib import Path
from operator import itemgetter
import re, sys
from collections import Counter

data = (Path(__file__).resolve().parents[1] / "lean/Fto/Data.lean").read_text()
initial, *rows = [int(x, 16).to_bytes(60, "little") for x in re.findall("0x[0-9a-f]+",data)]
def apply(s, p):
    return bytes(s[j] for j in p)
move_maps = [itemgetter(*p) for p in rows[:16]]
frames = [apply(initial, p) for p in rows[16:]]
faces = ["U","R","L","F","B","BR","BL","D"]
native = [2,4,6,0,7,1,5,3]
def move(m):
    f = faces.index(m.rstrip("'"))
    prime = (f.bit_count() % 2 == 0) ^ m.endswith("'")
    return native[f]+8*prime

def incident(v, f):
    return (f >> (2 - v//2) & 1) == (v & 1)
edges = [(i,j) for i in range(6) for j in range(i+1,6) if i//2!=j//2]
facepairs = [[f for f in range(8) if incident(i,f) and incident(j,f)] for i,j in edges]
edgeID = {tuple(sorted(pair)):24+i for i,pair in enumerate(facepairs)}
def project(s):
    assert len(s)==72 and all(v in range(8) for v in s)
    c = [native[s[9*native.index(initial[i])+i//8]] for i in range(24)]
    e = [edgeID[tuple(sorted(s[9*f+3+(3-i//2-j//2)] for f in pair))]
         for (i,j),pair in zip(edges,facepairs)]
    a = [36+native[s[9*native.index(initial[i]-36)+6+i%3]] for i in range(36,60)]
    return bytes(c+e+a)
assert project([i//9 for i in range(72)]) == initial

def record(line):
    raw, solution = line.strip().split("\t")
    s = project(list(map(int,raw)))
    w = list(map(move,solution.split()))
    end = s
    for m in w:
        end = bytes(move_maps[m](end))
    assert len(w)<=32
    return int.from_bytes(s,'little'), w, frames.index(end)
def lines(source):
    if source.is_dir():
        for f in sorted(source.iterdir()):
            if f.name.isdigit():
                yield f.name+'\t'+f.read_text()
    else:
        yield from source.open()
if __name__ == "__main__":
    seen=set()
    lens=Counter()
    with open(sys.argv[2],"w") as dst:
        for line in lines(Path(sys.argv[1])):
            s,w,r=record(line)
            assert s not in seen
            seen.add(s)
            lens[len(w)]+=1
            print(s, r, *w, file=dst)
    print("distinct",len(seen),"lengths",sorted(lens.items()))
