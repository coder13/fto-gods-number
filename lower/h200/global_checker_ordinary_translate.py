"""Deduplicate actual fixed-B blocks reached by common left extensions."""
from global_checker_all_stripes import *
from global_checker_rectangle_membership import btrits,rotations,palette
from model import allow
from pathlib import Path
def run():
    start=perf_counter()
    path=Path(sys.argv[1])
    heads=[]
    for l in path.read_text().splitlines():
        n,w,s=l.split()
        require(n=='5' and len(w)==10,'head')
        heads.append(mul(play(identity,[int(c,16) for c in w]),bytes.fromhex(s)))
    require(len(heads)==17 and len(set(heads))==1,'aligned')
    tail=heads[0]
    undo={mul(solved,p)[:24]:inv(p) for p in bank(B)}
    offsets={edge(mul(play(identity,btrits(i)),r)):mul(play(identity,btrits(i)),r)
             for i in range(81) for r in rotations}
    reps={}
    panel={}
    for line in Path('results/global-ordinary184/ordinary.tsv').read_text().splitlines():
        j,_,v=line.split()
        y=bytes.fromhex(v)
        k=sig(solved[:24]+y[:12])
        reps[k]=edge(solved[:24]+y[:12])
        panel[k]=y[12:]
    require(len(panel)==64,'ordinary')
    keys={}
    count=Counter()
    draws=Counter()
    def visit(p,n,last):
        if n<5 or last%8 in A:
            y=mul(p,tail)
            k=sig(y)
            e=edge(y)
            r=reps.setdefault(k,e)
            if e!=r:y=mul(y,offsets[mul(inv(e),r)])
            z=mul(y,undo[y[:24]])
            if z not in keys or keys[z]>n:
                if z in keys:
                    count[keys[z]]-=1
                    if panel.get(k)==palette(z):draws[keys[z]]-=1
                keys[z]=n
                count[n]+=1
                if panel.get(k)==palette(z):draws[n]+=1
        if n<5:
            for m in range(16):
                if n and not allow[16*last+m]:continue
                if n==4 and m%8 not in A:continue
                visit(mul(p,moves[m]),n+1,m)
    visit(solved,0,0)
    print(len(keys),count,draws,perf_counter()-start)
if __name__=='__main__':run()
