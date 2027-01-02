"""Reconcile completed and interrupted CPU pilots and replay all words."""
from pathlib import Path
from contextlib import redirect_stdout
import argparse
from fixed_verify import verify
from model import require


def join(a):
    rows={}
    for directory in a.runs:
        for path in sorted(directory.glob('*.tsv')):
            for line in path.read_text().splitlines():
                start,word=line.split('\t')
                require(start not in rows or rows[start]==word,'conflicting rerun')
                rows[start]=word
    require(rows,'no rows')
    tmp=a.out.with_suffix('.tmp')
    tmp.write_text(''.join(f'{s}\t{w}\n' for s,w in sorted(rows.items())))
    with a.out.with_suffix('.remaining').open('w') as f,redirect_stdout(f):
        verify(a.catalogue,a.starts,tmp,23)
    tmp.replace(a.out)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('catalogue',type=Path)
    ap.add_argument('starts',type=Path)
    ap.add_argument('out',type=Path)
    ap.add_argument('runs',nargs='+',type=Path)
    join(ap.parse_args())
