"""Remove only independently replayed solutions from an axis probe."""
import argparse
from pathlib import Path
import sys
from positive import convert, stickers32
from model import require, frames, step, play


def verify(inputs,solutions,limit=23):
    remaining={}
    rots=list(stickers32.frames())
    turns=stickers32.moves()
    goals={step(stickers32.SOLVED,r) for r in rots}
    for line in inputs.read_text().splitlines():
        raw,i,corner,body=line.split()
        x=bytes(map(int,raw))
        require(raw not in remaining and len(x)==72 and max(x)<8,'invalid input')
        require(bytes.fromhex(corner+body) in {convert.project(step(x,r)) for r in rots},
                'input disagrees with body')
        remaining[raw]=line
    initial=len(remaining)
    for line in solutions.read_text().splitlines():
        raw,word=line.split('\t')
        remaining.pop(raw)
        y=bytes(map(int,raw))
        for m in word.split():
            y=step(y,turns[m])
        s,w,r=convert.record(line)
        require(len(w)<=limit and y in goals and play(s.to_bytes(60,'little'),w)==frames[r],
                'failed replay')
    print('limit',limit,'verified',initial-len(remaining),'remaining',len(remaining),file=sys.stderr)
    for line in remaining.values():
        print(line)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('inputs',type=Path)
    ap.add_argument('solutions',type=Path)
    ap.add_argument('--limit',type=int,choices=range(23,33),default=23)
    args=ap.parse_args()
    require(__debug__,'enable assertions')
    verify(args.inputs,args.solutions,args.limit)
