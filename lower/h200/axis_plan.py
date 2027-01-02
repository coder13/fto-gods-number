"""Prepare a canonical search for one alternative axis body.

The first positional input is a verified axis export (possibly filtered).
Select one body by its integer catalogue index. Body bytes must agree
with the locally regenerated catalogue. No numbered job is launched.
"""
import argparse
from pathlib import Path
import subprocess
import sys
from axis import catalog
from model import close_corners, play, solved, require, witness
from prefix23 import checked
from run import parse, prefix_count, HERE


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('inputs',type=Path)
    ap.add_argument('index',type=int)
    ap.add_argument('directory',type=Path)
    ap.add_argument('--engine',type=Path,required=True)
    ap.add_argument('--compact',action='store_true')
    ap.add_argument('--batch',type=int,choices=(8192,16384,32768,65536))
    ap.add_argument('--depth',type=int,choices=[21,22,23],default=23)
    a=ap.parse_args()
    require(__debug__,'enable assertions')
    rows=[line.split() for line in a.inputs.read_text().splitlines()]
    targets=[r for r in rows if int(r[1])==a.index]
    require(targets and a.index>=0,'no such body in input')
    base,n,_=list(catalog())[a.index]
    body=play(solved,parse(base))[24:]
    from positive import stickers32, convert
    from model import step
    by_move={convert.move(k):p for k,p in stickers32.moves().items()}
    for raw,_,corner,encoded in targets:
        require(encoded==body.hex(),'wrong catalogue body')
        require(close_corners(base,{corner})=={corner},'not fixed by body symmetry')
        w=witness(parse(base),bytes.fromhex(corner))
        y=stickers32.SOLVED
        for m in w:
            y=step(y,by_move[m])
        require(convert.project(y)==bytes.fromhex(corner)+body and
                bytes(map(int,raw)) in {step(y,p) for p in stickers32.frames()},'physical start')
    jobs=prefix_count(dict(base=base,split=4,pair=True))
    keep=checked(base,4)
    print('body',a.index,'order',n,'targets',len(targets),'required shards',len(keep),'of',jobs,
          flush=True)
    subprocess.run([sys.executable,'-B',str(HERE/'run.py'),'init',str(a.directory),
                    '--engine',str(a.engine),'--base',base,'--orbit','--pair','--fast',
                    '--depth',str(a.depth),'--radius','10' if a.compact else '11',
                    '--split','4','--shards',str(jobs),'--batch',str(a.batch or (8192 if a.compact else 65536))],
                   check=True)


if __name__=='__main__':
    main()
