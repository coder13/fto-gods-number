"""Upper bound on one-shot extension classes from a frozen witness ledger."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
from extend23 import check
from model import require

def count(path):
    raw=gzip.decompress(path.read_bytes())
    lengths=Counter();keys=set()
    for line in raw.decode().splitlines():
        key,state,word=line.split()
        s=bytes.fromhex(state);w=tuple(int(c,16) for c in word)
        require(key==sha256(s).hexdigest() and key not in keys,'source key')
        require(len(w)<=23,'source length')
        check(s,w)
        keys.add(key);lengths[len(w)]+=1
    # Every extension is at most the remaining budget. Enumerate all move
    # strings, including redundancies, to obtain an unconditional ceiling.
    # A symmetry image adds no new canonical class if the move action
    # is equivariant, as checked by Canonical in target_ownership.py.
    ceiling=sum(v*sum(16**d for d in range(24-n)) for n,v in lengths.items())
    return dict(source_sha256=sha256(raw).hexdigest(),sources=len(keys),
        lengths=dict(sorted(lengths.items())),one_shot_class_ceiling=ceiling,
        scope='Includes length zero and counts all 16-way strings separately. No new shorter source solutions, alternate source witnesses or repeated reoptimization included.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('ledger',type=Path)
    a=p.parse_args();print(json.dumps(count(a.ledger),indent=2))
