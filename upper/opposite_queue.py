"""Check new pointwise residuals while the rank-ten scan is running.

Run from data/upper. Each group is committed only after both kinds of
evidence replay. The combined output is rechecked from the original
blocks even when resuming. All inputs must be native, fixed-frame starts.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from contextlib import redirect_stdout
import os
import subprocess as sp
import time

from all_blocks import file
from opposite_check import check
from point_cert import catalogue
from pointwise import collect
from rank_checkpoint import batches
from uniform_blocks import BIN


def lines(path):
    return path.read_bytes().splitlines(keepends=True)


def extend(old, stop, until, cutoff):
    src = Path(f'pointwise{until}.starts')
    collect(until)
    previous = lines(Path(f'pointwise{stop}.starts'))
    now = lines(src)
    assert now[:len(previous)] == previous
    suffix = now[len(previous):]
    out = f'both{until}'
    new = f'{out}-new'
    todo = Path(new+'.input')
    todo.write_bytes(b''.join(suffix))
    if suffix:
        sp.run([BIN.parent/'opposite',todo,new],check=True,
               env=dict(os.environ,RAYON_NUM_THREADS='1'))
        check(todo,new)
    else:
        for ext in ('.shallow','.starts','.txt'):
            Path(new+ext).write_bytes(b'')
    n = len(lines(Path(new+'.starts')))
    with open(new+'.tsv','wb') as f:
        if n:
            assert cutoff-time.time() > 90
            sp.run([BIN.parent/'solve-list',new+'.txt',str(cutoff),'0',str(n),
                    '--rescue',str(n),str(n)],stdout=f,check=True)
    for ext in ('.shallow','.starts','.txt','.tsv'):
        Path(out+ext).write_bytes(Path(old+ext).read_bytes()+Path(new+ext).read_bytes())
    print('through',until,'new starts',len(suffix),'new direct',n)
    validate(until)
    Path(out+'.checked').write_text(sha256(src.read_bytes()).hexdigest()+'\n')


def validate(stop):
    tag = f'both{stop}'
    src = Path(f'pointwise{stop}.starts')
    check(src,tag)
    catalogue(Path(tag+'.starts'),None,Path(tag+'.tsv'),None)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--from-checked',type=int,required=True)
    p.add_argument('--until',type=int,required=True)
    p.add_argument('--cutoff',type=int,required=True,help='Unix time')
    p.add_argument('--batch',type=int,default=4,help='number of all-shape groups per check')
    a=p.parse_args()
    start=a.from_checked
    assert __debug__ and 0 < start < a.until <= 766 and a.batch > 0
    groups=list(batches(a.until))
    assert start in [j for i,j in groups]
    collect(start)
    validate(start)
    groups=[(i,j) for i,j in groups if i>=start]
    for k in range(0,len(groups),a.batch):
        current = groups[k:k+a.batch]
        end = current[-1][1]
        while not all(file(f'{i}-{j}','done').exists() for i,j in current):
            if a.cutoff-time.time() <= 90:
                raise TimeoutError('waiting for all-shape batches')
            time.sleep(10)
        with open(f'both{end}-audit.log','w',buffering=1) as log,redirect_stdout(log):
            extend(f'both{start}',start,end,a.cutoff)
        print('checked',end,flush=True)
        start=end


if __name__ == '__main__':
    main()
