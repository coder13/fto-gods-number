"""Map the simultaneous-eleven certificates back to the eliminated family.

Print a checked shorter word for every representative, in original order.
"""
import re,sys
from pathlib import Path
from collections import Counter
from model import ROOT,group_actions,step,identity,moves,play,frames,require,undo
from positive import convert,stickers32

def replay(path):
    table={}
    for line in path.read_text().splitlines():
        k,s,w=line.split('\t')
        x=convert.project(list(map(int,s)))
        if not table: body=x[24:]
        require(x[24:]==body and x[:24].hex()==k,'body')
        table[x[:24]]=[convert.move(m) for m in w.split()]
    require(len(table)==11520,'table size')
    trans={}
    for p,c in group_actions():
        b=step(c,step(bytes(24)+body,p))[24:]
        if b not in trans:
            inverse=bytes(p.index(i) for i in identity)
            rename=[moves.index(step(inverse,step(m,p))) for m in moves]
            trans[b]=(p[:24],c,rename)
    lookup={}
    goals={convert.project(y):y for r in stickers32.frames()
           for y in [step(stickers32.SOLVED,r)]}
    geo={convert.move(name):p for name,p in stickers32.moves().items()}
    counts=Counter()
    for file in sorted((ROOT/'lean/Fto/Proofs').glob('B*.lean')):
        for raw,frame,word in re.findall(r'⟨0x([0-9a-f]+),\s*(\d+),\s*\[([0-9, ]+)\]⟩',file.read_text()):
            x=bytes.fromhex(raw)[::-1]
            old=list(map(int,word.split(',')))
            require(play(x,old)==frames[int(frame)],'source word')
            b=x[24:]
            if b not in lookup:
                p,c,t=trans[b]
                lookup[b]={step(c,step(k,p)):k for k in table}
            k=lookup[b][x[:24]]
            w=[trans[b][2][m] for m in table[k]]
            if len(old)<len(w): w=old
            y=play(x,w)
            require(y in goals and len(w)<=22,'native replay')
            start=goals[frames[int(frame)]]
            for m in undo(old): start=step(start,geo[m])
            require(convert.project(start)==x,'original start')
            end=start
            for m in w: end=step(end,geo[m])
            require(end==goals[y],'physical replay')
            counts[len(w)]+=1
            print(''.join(map(str,start)),frames.index(y),*w)
    require(sum(counts.values())==2928,'source coverage')
    print('verified',sum(counts.values()),'lengths',sorted(counts.items()),file=sys.stderr)

if __name__=='__main__': replay(Path(sys.argv[1]))
