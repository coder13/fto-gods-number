"""Order additional bodies by symmetry and independently screened targets.

All inputs affect priority only. Every selected job still searches the
whole corner set, with the usual positive early exit.
"""
from collections import Counter,defaultdict
from pathlib import Path
from model import require
import sys

def unresolved(path):
    return Counter(int(row.split()[1]) for row in path.read_text().splitlines())

def queue(parent,dest):
    eight=(parent/'extra8').read_text().splitlines()
    twelve=(parent/'next/extra12').read_text().splitlines()
    eleven=(dest/'eleven').read_text().splitlines()
    require(len(eight)==1344 and len(eleven)==1 and len(twelve)==62,'catalogue')
    merged=eight+eleven+twelve
    (dest/'catalogue').write_text('\n'.join(merged)+'\n')
    first=31+len(eight)
    screen=parent/'next'
    open8=unresolved(screen/'miss23')
    open12=unresolved(screen/'remain12b')
    groups=[(int(row.split()[0]),int(row.split()[1])) for row in eight]
    top=[i for i,(_,g) in enumerate(groups,31) if g==24]
    require(len(top)==10,'order 24')
    top.sort(key=lambda i:(-open8[i],i))
    # The extra12 screen uses local indices beginning at 31.
    medium=sorted(open12,key=lambda i:(-open12[i],int(twelve[i-31].split()[0]),i))
    rows={s.split()[0]:int(s.split()[1]) for s in (screen/'miss23').read_text().splitlines()}
    tied=Counter()
    high=Counter()
    for path in (screen/'screen').glob('in-*.log'):
        for l in path.read_text().splitlines():
            if l.startswith('uncovered '):
                _,a,b,raw=l.split()
                i=rows[raw]
                if min(int(a),int(b))>=10:
                    tied[i]+=1
                    if max(int(a),int(b))==11: high[i]+=1
    low=[i for i in open8 if i not in top]
    low.sort(key=lambda i:(-high[i],-tied[i],-open8[i],i))
    ids=top+[first]+[first+1+i-31 for i in medium]+low
    require(len(ids)==len(set(ids)) and max(ids)<len(merged)+31,'unexpected queue')
    print(*ids)

if __name__=='__main__':
    queue(Path(sys.argv[1]),Path(sys.argv[2]))
