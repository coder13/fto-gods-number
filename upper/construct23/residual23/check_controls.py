"""Check the stored planted full-state beam witnesses."""
from pathlib import Path
import hashlib
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'upper/construct23'))
sys.path.insert(0,str(ROOT/'lower/h200'))
from extend23 import check
for side in (0,1):
    targets=dict(l.split() for l in (HERE/f'control-{side}-targets.tsv').open())
    words=dict(l.split() for l in (HERE/f'control-{side}-solutions.tsv').open())
    assert set(targets)==set(words) and len(targets)==16
    for a,w in words.items():
        s=bytes.fromhex(targets[a])
        assert hashlib.sha256(s).hexdigest()==a
        check(s,tuple(int(c,16) for c in w))
    print('side',side,'verified controls',len(words))
