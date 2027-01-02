"""Report fully supplied families in the selected catalogue without double counting."""
import argparse
from pathlib import Path

HERE=Path(__file__).resolve().parent


def progress(extra=()):
    pilot=HERE/'results/pilot24'
    previous={int(s.split()[0]) for s in
              (pilot/'index-at-handoff.tsv').read_text().splitlines()[1:]}
    queued={int(s.split()[0]) for s in (pilot/'queue.tsv').read_text().splitlines()[1:]}
    current={}
    for path in (HERE/'results/runpod-a40/completed.tsv',*extra):
        for line in path.read_text().splitlines()[1:]:
            family,depth,*_=line.split()
            family,depth=int(family),int(depth)
            if family not in previous|queued or depth>23:
                raise ValueError('invalid completed family')
            current[family]=min(depth,current.get(family,depth))
    covered=previous|set(current)
    return dict(covered=len(covered),selected=len(previous|queued),
                remaining=len(queued-covered),prior=len(previous),
                new=len(set(current)-previous))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('additional',type=Path,nargs='*')
    print(progress(ap.parse_args().additional))
