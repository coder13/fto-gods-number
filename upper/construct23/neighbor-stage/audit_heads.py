"""Check the eleven pinned head witnesses without enumerating their orbits."""
import hashlib
from pathlib import Path
import re
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'lower/h200'))
from model import frames, identity, play, undo, require
from extend23 import check

def main():
    raw=(HERE/'input/motif-heads.tsv').read_bytes()
    require(hashlib.sha256(raw).hexdigest()=='930e0dfb5d2de68e1a9f826f34fc369184721ded043f48caadadf31a1eb0876d','source hash')
    rows=[l.split() for l in raw.decode().splitlines()]
    require(len(rows)==11,'head count')
    lean=(ROOT/'upper/construct23/ElevenBlocks.lean').read_text()
    entries=re.findall(r'^  \| (\d+) => \((\d+), \[([\d,]*)\]\)$',lean,re.M)
    require(len(entries)==11,'Lean head count')
    for n,((cut,key,j,u,v,w,h),(idx,jj,nums)) in enumerate(zip(rows,entries,strict=True)):
        parse=lambda s: [int(c,16) for c in s]
        head=parse(u);tail=parse(v)
        require((int(idx),int(jj),list(map(int,nums.split(','))))==(n,int(j),head),'Lean head')
        require(len(head)+11<=23 and all(c in '3467bcef' for c in v),'budget or B')
        require(play(identity,head+tail)==play(identity,parse(w)),'labelled action')
        target=bytes.fromhex(h)
        require(play(frames[int(j)],head+tail)==target,'physical endpoint')
        check(target,undo(head+tail),limit=len(head+tail))
    print('11 head witnesses: native and geometric replay, Lean head data aligned')
if __name__=='__main__': main()
