"""Generate legal short H x H controls for the exact tail join."""
import argparse
import hashlib
from pathlib import Path
import random
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'upper/construct23'))
from short_receipts import play
from model import solved

def make(side):
    rng=random.Random(239923+side)
    a=[0,1,2,5,8,9,10,13] if not side else [3,4,6,7,11,12,14,15]
    b=[3,4,6,7,11,12,14,15] if not side else [0,1,2,5,8,9,10,13]
    out=[]
    for i in range(16):
        w=[rng.choice(a) for _ in range(i%5)]+[rng.choice(b)]+[rng.choice(a) for _ in range(i%7)]
        s=play(solved,w)
        out.append(hashlib.sha256(s).hexdigest()+'\t'+s.hex()+'\n')
    return ''.join(out)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('side',type=int,choices=[0,1]);a=p.parse_args()
    print(make(a.side),end='')
