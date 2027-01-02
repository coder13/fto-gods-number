from pathlib import Path
from collections import Counter
import sys
d=Path(sys.argv[1]);p=Path(__file__).parent
def read(n):return dict(map(str.split,(p/(n+'.tsv')).read_text().splitlines()))
b,h,s=map(read,('blind','high','distinct'))
assert h.keys()<=s.keys()
rows={}
for group in [b,h,s]:
    for x,v in group.items():rows[x]=min(v,rows.get(x,v),key=lambda w:(len(w),w))
print('shared',len(h.keys()&b.keys()),'union',len(rows),'sizes',Counter(map(len,rows.values())))
(p/'union.tsv').write_text(''.join(x+'\t'+rows[x]+'\n' for x in sorted(rows)))
rank={int(l.split()[0]):i for i,l in enumerate((d/'stream/exact.tsv').read_text().splitlines())}
body=Counter(x[48:] for x in rows)
gaps=[]
with (d/'eight-g/union.bin').open('rb') as f:
    for key,n in body.items():
        y=bytes.fromhex(key)
        k=int(''.join(str((36,37,38,41).index(y[i-24])) for i in (*range(36,45),51,52,53)),4)
        f.seek(rank[k]*1440)
        gaps.append(11520-int.from_bytes(f.read(1440),'little').bit_count()-n)
print('bodies',len(body),'minimum remaining vs dense alone',min(gaps))
