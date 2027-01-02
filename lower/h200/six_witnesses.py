"""Replay the frozen positive samples, including the raw midpoint paths."""
from pathlib import Path
from tempfile import TemporaryDirectory
from model import require
from order_six import audit,targets,ROOT
from six_sample import replay,lifted,model

BANK=ROOT/'six-samples'
# Each entry records the original query, not just the targets that succeeded.
# A failed sample is never used to eliminate a target.
QUERIES={
    'eight33':([33,34],True),
    'eight33-b':([33,34],True),
    'eight33-c':([33],True),
    'fixed10486':(list(range(10486,10492)),True),
    'sample33':([33,34,35],False),
    'sample1080':(list(range(1080,1092)),False),
    'sample-edges-a':([33,34,*range(1074,1080),*range(10510,10516)],False),
}


def samples(q):
    rows=[]
    for name,(indices,_) in QUERIES.items():
        supplied=(BANK/name/'words.tsv').read_text().splitlines()
        require(all(int(line.split()[0]) in indices for line in supplied),'unrequested word')
        rows.extend(supplied)
    return audit(q,rows)


def verify(q=None):
    if q is None:q=targets()
    accepted=samples(q)
    with TemporaryDirectory() as tmp:
        edges,cs=model(Path(tmp))
        for name,(indices,multi) in QUERIES.items():
            rows={i:q[i] for i in indices}
            variants=lifted(rows) if multi else []
            trial=BANK/name
            words=replay(trial/'matches',9,q,indices,edges,cs,variants)
            require(words==(trial/'words.tsv').read_text(),'sample reconstruction')
    print('sample witnesses',len(accepted))


if __name__=='__main__':verify()
