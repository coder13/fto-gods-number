import gzip,json
from pathlib import Path
with open('known.jsonl','w') as f:
    for s in ('6','23'):
        for l in gzip.open('final-'+s+'.tsv.gz','rt'):
            i,x,w=l.split()
            if w!='-':print(json.dumps(dict(name=s,index=int(i),word=w)),file=f)
