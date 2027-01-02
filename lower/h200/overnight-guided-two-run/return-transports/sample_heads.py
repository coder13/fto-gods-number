"""Choose two deterministic uniform indices per depth-ten projected slice."""
from pathlib import Path
import random,struct
root=Path(__file__).resolve().parent
rng=random.Random(20270102)
with (root/"body-mitm10.bin").open("rb") as f,(root/"body-targets10.tsv").open("w") as out:
    for s in range(24):
        n=struct.unpack("<I",f.read(4))[0]
        chosen=sorted(rng.sample(range(n),min(2,n)));pos=0
        for k in chosen:
            f.seek(5*(k-pos),1);r,d=struct.unpack("<IB",f.read(5));pos=k+1
            out.write(f"{s}\t{r}\t{d}\n")
        f.seek(5*(n-pos),1)
    assert not f.read(1)
