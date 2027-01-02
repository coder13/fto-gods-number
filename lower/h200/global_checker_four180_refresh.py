"""Compare against the frozen 91682 snapshot by full physical state."""
from pathlib import Path
from hashlib import sha256
from model import require,frames,moves
from extend23 import check
import sys
path=Path(sys.argv[1])
data=path.read_bytes()
require(sha256(data).hexdigest()=='fc02d4ae6172b122709b5f3a7ca702d42f178324ce00637be5593e1a0b7d0ca3','snapshot')
tables=[bytes(m)+bytes(196) for m in moves]
seen=set()
for line in data.decode().splitlines():
    t,_,r,w,*_=line.split()
    p=bytes(range(60))
    for m in w:p=p.translate(tables[int(m,16)^8])
    seen.add((t,p.translate(frames[int(r)]+bytes(196)).hex()))
require(len(seen)==91682,'distinct')
hits=0
for line in Path(__file__).with_name('global_checker_four180.tsv').read_text().splitlines():
    t,x,w,*_=line.split()
    check(bytes.fromhex(x),[int(m,16) for m in w])
    if (t,x) not in seen:print(t,x,w,sep='\t')
    else:hits+=1
print('overlap',hits)
