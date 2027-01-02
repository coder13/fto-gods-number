"""Verify each positive probe in two representations and list remaining starts."""
from positive import convert,stickers32
from model import frames,step,require,play,solved
from run import parse
from collections import Counter
from pathlib import Path
import sys

def verify(extra,starts,output,bound=23):
    require(__debug__ and bound in (23,24,25),"budget")
    bodies={i:play(solved,parse(row.split()[2]))[24:] for i,row in enumerate(extra.read_text().splitlines(),31)}
    targets={s.split()[0]:s.split()[1:] for s in starts.read_text().splitlines()}
    require(len(targets)==len(starts.read_text().splitlines()),'duplicate input')
    turns=stickers32.moves()
    rots=list(stickers32.frames())
    goals={step(stickers32.SOLVED,p) for p in rots}
    counts=Counter()
    for line in output.read_text().splitlines():
        raw,word=line.split('\t')
        i,key=targets.pop(raw)
        x=bytes(map(int,raw))
        require(bytes.fromhex(key)+bodies[int(i)] in {convert.project(step(x,p)) for p in rots},'start mismatch')
        for token in word.split():
            x=step(x,turns[token])
        s,w,r=convert.record(line)
        require(x in goals and len(w)<=bound and play(s.to_bytes(60,'little'),w)==frames[r],'solution')
        counts[len(w)]+=1
    print('verified',sum(counts.values()),'lengths',sorted(counts.items()),'remaining',len(targets),file=sys.stderr)
    for raw,(i,key) in targets.items(): print(raw,i,key)

if __name__=='__main__':
    require(len(sys.argv) in (4,5),"arguments")
    verify(*map(Path,sys.argv[1:4]),bound=int(sys.argv[4]) if len(sys.argv)==5 else 23)
