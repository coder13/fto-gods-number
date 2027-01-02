"""Select a deterministic uncovered cell for independent restricted-route audit."""
from pathlib import Path
from itertools import combinations
import gzip,json,sys
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
p=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(p))
from model import solved,step
from global_checker_route import A,End
from global_checker_guard_slice_seeds import S
r=json.loads((root/"d7-v-d8-palettes.json").read_text())
q=r["thresholds"]["23"]["worst"][0]["palette_index"]
# Streaming seek avoids allocating an entire uncompressed prefix.
with gzip.open(root/"d8-union.ledger.gz","rb") as f:
    f.seek(q*2880);row=f.read(2880)
assert len(row)==2880
c=next(i for i in range(11520) if ((row[i>>2]>>(2*(i&3)))&3)==0)
colors=(36,37,38,41);codes=[]
for a in combinations(range(12),3):
    rest=tuple(i for i in range(12) if i not in a)
    for b in combinations(rest,3):
        rem=tuple(i for i in rest if i not in b)
        for d in combinations(rem,3):
            codes.append(sum(1<<(2*i) for i in b)+sum(2<<(2*i) for i in d)+
                         sum(3<<(2*i) for i in rem if i not in d))
v=sorted(codes)[q]
x=bytearray(bytes.fromhex((root/"body.hex").read_text()))
x=bytearray(bytes(24))+x
for j,k in enumerate(S[1]):x[k]=colors[(v>>(2*j))&3]
corners=sorted(step(solved,z)[:24] for z in End(A).core)
x[:24]=corners[c]
assert bytes(x[k] for k in S[0]).hex()=="27282a272b282a272b2a2b28"
(root/"restricted-hole.hex").write_text(bytes(x).hex()+"\n")
(root/"restricted-hole.json").write_text(json.dumps(dict(palette_index=q,corner_index=c,state=bytes(x).hex(),
    scope="Uncovered by the exhaustive ≤8 base + deterministic ≤3 edge bridge + two checkerboard runs at cost ≤23. Not an unrestricted distance lower bound."),indent=2)+"\n")
print(q,c,bytes(x).hex())
