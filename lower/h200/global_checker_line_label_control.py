"""Independent raw-site control for both depth-three histograms."""
from collections import Counter
from model import play,undo,moves,allow,frames
from itertools import product
from operator import itemgetter
import sys,subprocess
assert __debug__
colors=[bytes(60)]*60
for g in frames:
    row=bytearray(range(60))
    for a,b in zip(frames[0],g):row[a]=b
    colors[row.index(24)]=bytes(row)
data=b''.join(moves)+allow+b''.join(colors)+frames[0]
out=subprocess.check_output([sys.argv[1],'control'],input=data)
expected=Counter()
for line in out.splitlines():
    m,f,t,h,n=map(int,line.split())
    expected[m,f,t,h]=n*(12 if m==2 else 1)
J=itemgetter(*range(24,36),*range(45,51),*range(54,60))
actual=Counter()
for m in (1,2):
    shortest={};weights=Counter()
    for depth in range(4):
        for w in product(range(16),repeat=depth):
            if any(not allow[16*a+b] for a,b in zip(w,w[1:])):continue
            for x in ([bytes(range(60))] if m==1 else frames):
                label=J(play(x,w if m==1 else undo(w)))
                shortest.setdefault(label,depth)
                for f in range(8):
                    if not w or allow[16*w[-1]+f if m==1 else 16*f+w[0]]:
                        weights[f,label]+=1
    totals=Counter()
    for (f,k),n in weights.items():
        for t in range(shortest[k]+1):
            a=(f,t,k[:12])
            totals[a]=totals[a]+n if m==1 else max(totals[a],n)
    for (f,t,_),n in totals.items():actual[m,f,t,n]+=1
assert actual==expected
print(len(actual),'bins matched')
