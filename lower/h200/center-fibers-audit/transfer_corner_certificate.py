"""Apply the corner certificate after a supplied fixed-frame body alignment."""
import gzip
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import play, solved, undo
from audit_rows import native_end


def load_bank():
    with gzip.open(HERE/'corner-complete.json.gz','rt') as f:
        return {bytes.fromhex(k):tuple(int(c,16) for c in w)
                for k,w in json.load(f)['solutions'].items()}


def solve_after_alignment(x, prefix, bank):
    """Return a verified-by-construction <=23 word, or None if not certified."""
    if len(x)!=60 or len(prefix)>23: return None
    y=play(x,prefix)
    if y[24:]!=solved[24:]: return None
    tail=bank.get(y[:24])
    if tail is None or len(prefix)+len(tail)>23: return None
    return tuple(prefix)+tail


def main():
    bank=load_bank()
    # A concrete nontrivial alignment. Its inverse maps every solved-body
    # corner state to a distinct legal starting state.
    prefix=(0,1,2,3,4,5)
    count=0
    seen=set()
    for c,w in bank.items():
        if len(w)>23-len(prefix): continue
        y=c+solved[24:]
        x=play(y,undo(prefix))
        v=solve_after_alignment(x,prefix,bank)
        assert v is not None and len(v)<=23
        assert play(x,v)==solved and native_end(x,v)==solved
        assert x not in seen
        seen.add(x)
        count+=1
    print(json.dumps(dict(prefix=''.join(format(m,'x') for m in prefix),
        prefix_cost=len(prefix),tail_budget=23-len(prefix),distinct_states=count,
        scope='Preimages of certified solved-body corner states under this one prefix.'
    ),indent=2))


if __name__=='__main__':
    main()
