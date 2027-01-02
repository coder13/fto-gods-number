"""Cross-check the axis-21 Lean witness against a live or archived plan.

The audit does not establish completeness of worker execution.
"""
import argparse
import json
import re
from pathlib import Path
from geometry_audit import main as geometry
from model import (ROOT, GEN, literals, solved, identity, play, frames, require,
                   step, stabilizer, seconds)
from positive import stickers32, convert
from run import parse, read, digest, check_receipt, receipt
from prefix23 import checked


def audit(folder, engine):
    plan=read(folder/'plan.json')
    require(__debug__ and plan['pair'] and plan['orbit'] and plan['split']==4
            and plan['shards']==1248 and plan['depth'] in (22,23),'unexpected plan')
    if engine:
        require(digest(engine)==plan['engine'],'worker changed')
    for name in ('lean/Fto/Data.lean','lean/Fto/Generators.lean'):
        require(digest(ROOT/name)==plan['sources'][name],'model changed')
    base=plan['base']
    root=play(solved,parse(base))
    lean=ROOT/'lean/Fto/Lower'
    source=(lean/'Axis21.lean').read_text()
    x=int(re.search(r'def candidate : State := readSite (0x[0-9a-f]+)',source)[1],16).to_bytes(60,'little')
    word=json.loads(re.search(r'def solution : List Move :=\s*(\[.*?\])',source)[1])
    require(root[24:]==x[24:] and len(word)==24 and play(x,word)==frames[6],'witness mismatch')
    rotations={convert.project(y):y for p in stickers32.frames()
               for y in [step(stickers32.SOLVED,p)]}
    require(set(rotations)==set(frames) and len(rotations)==12,'frame set mismatch')
    moves={convert.move(m):t for m,t in stickers32.moves().items()}
    y=rotations[frames[6]]
    for m in reversed(word):
        y=step(y,moves[m^8])
    require(convert.project(y)==x,'geometric start')
    for m in word:
        y=step(y,moves[m])
    require(y==rotations[frames[6]],'geometric end')
    pairs=(lean/'Axis21Pairs.lean').read_text()
    paths=json.loads(pairs.split('List (List Generator) :=')[1].split('def keep')[0])
    keep=json.loads(re.search(r'b ∈ \((\[.*?\]) : List Move\)',pairs)[1])
    require(tuple(keep)==seconds(base),'opening order mismatch')
    raw=literals(GEN)
    actions=set()
    for path in paths:
        p,c=identity,identity
        for g in path:
            p,c=step(p,raw[g]),step(raw[g+6],c)
        require(step(c,step(x,p))==x,'candidate moved')
        actions.add((p,c))
    require(len(actions)==48 and actions==set(stabilizer(base)[0]),'stabilizer mismatch')
    print('24-turn witness, 12 frames, 48 actions and six second turns agree')
    geometry(base)
    ids=checked(base,4)
    done=0
    for i in ids:
        f=receipt(folder,i)
        if f.exists():
            hits=check_receipt(plan,i,read(f),root)
            if x[:24].hex() in hits:
                print('short solution in shard',i,hits[x[:24].hex()])
            done+=1
    print('receipts checked',done,'of',len(ids),'through',plan['depth'])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--engine',type=Path)
    a=ap.parse_args()
    audit(a.folder,a.engine)
