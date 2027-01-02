"""Extract disjoint deterministic holdout panels from the original token lists."""
import argparse, hashlib, random
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("source",type=Path)
p.add_argument("destination",type=Path)
p.add_argument("--count",type=int,default=1024)
a=p.parse_args()
if a.count<2: raise ValueError("count")
for panel in range(2):
    (a.destination/str(panel)).mkdir(parents=True,exist_ok=False)
for key in (304980,328935,262063,44438):
    name=f"g{key}.right"
    source=a.source/name
    size=source.stat().st_size
    if size%8: raise ValueError(name)
    n=size//8
    excluded={i*(n-1)//(m-1) for m in (256,1024,16369,262129) for i in range(m)}
    rng=random.Random(f"fto-mixed-holdout-v1-{key}")
    indices=[]
    while len(indices)<2*a.count:
        i=rng.randrange(n)
        if i not in excluded:
            excluded.add(i); indices.append(i)
    with source.open("rb") as f:
        for panel in range(2):
            selected=indices[panel*a.count:(panel+1)*a.count]
            data=bytearray()
            for i in selected:
                f.seek(8*i); chunk=f.read(8)
                if len(chunk)!=8: raise ValueError("short read")
                data.extend(chunk)
            (a.destination/str(panel)/name).write_bytes(data)
            print(panel,key,len(selected),hashlib.sha256(data).hexdigest())
