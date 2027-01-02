"""Check an explicit physical solution per corner, without any worker receipts."""
from pathlib import Path
from collections import Counter
from operator import itemgetter
import argparse
from audit_rows import corners
from positive import convert, stickers32
from model import play, solved, step, frames, require
from run import parse
from symmetric import make


def check(files,base):
    body=play(solved,parse(base))[24:]
    targets=corners()
    # Apply every move in written order on both independent representations.
    turns={name:(itemgetter(*p),convert.move_maps[convert.move(name)])
           for name,p in stickers32.moves().items()}
    digits=bytes.maketrans(b'01234567',bytes(range(8)))
    goals={x:convert.project(x) for r in stickers32.frames()
           for x in [step(stickers32.SOLVED,r)]}
    require(set(goals.values())==set(frames),'frame census')
    shortest={}
    for file in files:
        for line in file.read_text().splitlines():
            key,raw,word=line.split('\t')
            c=bytes.fromhex(key)
            require(len(raw)==72 and raw.isascii() and raw.isdigit(),'invalid sticker text')
            x=raw.encode('ascii').translate(digits)
            require(c in targets and len(x)==72 and max(x)<8,'wrong start')
            require(convert.project(x)==c+body,'wrong corner or body')
            y=x
            native=c+body
            path=word.split()
            require(len(path)<=23,'overlong solution')
            for token in path:
                physical_turn,native_turn=turns[token]
                y=physical_turn(y)
                native=native_turn(native)
            require(goals.get(bytes(y))==bytes(native),'failed solution')
            shortest[c]=min(len(path),shortest.get(c,24))
    require(set(shortest)==targets,'incomplete corner coverage')
    print('verified',len(shortest),'distinct positions, supplied lengths',
          sorted(Counter(shortest.values()).items()))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('files',type=Path,nargs='+')
    ap.add_argument('--base',default=make())
    args=ap.parse_args()
    require(__debug__,'enable assertions')
    check(args.files,args.base)
