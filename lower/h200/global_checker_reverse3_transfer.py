"""Physical reciprocal transport restricted to one original solved-centre body."""
import gzip,sys
from pathlib import Path
from model import solved,group_actions,play,step,undo,require
from extend23 import check,rename
folder=Path('results/global-reverse3')
def run():
    target=solved[:24]+bytes(24+i for i in (6,3,1,4,2,7,5,0,10,8,9,11))+solved[36:]
    prior=set()
    for name in ('solutions','extra'):
        with gzip.open(folder/(name+'.tsv.gz'),'rt') as f:
            prior.update(bytes.fromhex(l.split()[0]) for l in f)
    orig={s for s in prior if s[24:]==target[24:]}
    require(len(orig)==5222,'snapshot')
    frames={}
    bank={}
    for l in Path(sys.argv[1]).read_text().splitlines():
        s,h=l.split()
        w=[int(i,16) for i in h]
        check(bytes.fromhex(s),w)
        z=play(solved,w)
        if z[24:] not in frames:
            frames[z[24:]]=[(p,c) for p,c in group_actions() if step(c,step(z,p))[24:]==target[24:]]
        require(len(frames[z[24:]])==2,'alignment')
        for p,c in frames[z[24:]]:
            v=step(c,step(z,p))
            solution=rename(p,undo(w))
            check(v,solution)
            if v not in bank or len(solution)<len(bank[v]):bank[v]=solution
    print('distinct',len(bank),'prior',len(bank.keys()&prior),'fresh',len(bank.keys()-prior),'missing',11520-len(bank.keys()|orig))
    Path(sys.argv[2]).write_text(''.join(v.hex()+'\t'+''.join(format(k,'x') for k in bank[v])+'\n' for v in sorted(bank.keys()-prior)))
if __name__=='__main__':run()
