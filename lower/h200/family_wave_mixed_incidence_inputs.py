"""Reproduce the legal controls for the cross-checkerboard incidence test."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random

from model import group_actions, play, require, solved, step


def generate():
    rng=Random(8432901)
    actions=group_actions()
    items=[('solved',[]),('one',[0]),('two',[0,3]),('three',[0,3,9])]
    for j in range(32):
        w=[rng.randrange(16) for _ in range(128 if j<16 else 512)]
        x=play(solved,w)
        require(sum(step(c,step(x,p))==x for p,c in actions)==1,'stabilizer')
        items.append((f'walk{len(w)}-{j}',w))
    raw=b''.join(play(solved,w) for _,w in items)
    meta=[dict(id=k,scramble=''.join('0123456789abcdef'[m] for m in w)) for k,w in items]
    return raw,json.dumps(meta,indent=2)+'\n'


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    a=p.parse_args();a.directory.mkdir(parents=True,exist_ok=True)
    raw,meta=generate()
    (a.directory/'incidence-states').write_bytes(raw)
    (a.directory/'incidence-inputs.json').write_text(meta)
    print('state sha256',sha256(raw).hexdigest())
