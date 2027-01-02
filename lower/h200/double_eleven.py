"""Group the simultaneous distance-eleven Lean examples by noncorner body."""
import re,sys
from collections import Counter
from model import ROOT,step,group_actions,stabilizer,play,frames,require
from symmetric import realize

def group_examples():
    where={}
    counts=Counter()
    for path in sorted((ROOT/'lean/Fto/Proofs').glob('B*.lean')):
        for x,f,w in re.findall(r'⟨0x([0-9a-f]+),\s*(\d+),\s*\[([0-9, ]+)\]⟩',path.read_text()):
            row=bytes.fromhex(x)[::-1]
            moves=list(map(int,w.split(',')))
            require(len(row)==60 and play(row,moves)==frames[int(f)],'bad example')
            if row[24:] not in where:
                base=realize(row)
                g,first=stabilizer(base)
                key=len(first),len(g),base
                for p,c in group_actions():
                    where[step(c,step(row,p))[24:]]=key
            counts[where[row[24:]]]+=1
    require(sum(counts.values())==2928,'expected original exceptional set')
    for row,n in counts.items():
        print(*row)
        print('first,order,examples',row[0],row[1],n,file=sys.stderr)

if __name__=='__main__':
    group_examples()
