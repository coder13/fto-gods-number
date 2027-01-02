"""Check each corner-only certificate against native and geometric models."""
import argparse
import gzip
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import corner_tree, play, solved
from extend23 import check
from audit_rows import corners


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('certificate',type=Path)
    args=ap.parse_args()
    with gzip.open(args.certificate,'rt') as f: cert=json.load(f)
    fmt=cert['format']
    assert fmt in ('FTO corner-only correction v1','FTO complete corner-only correction v1')
    limit=23 if fmt=='FTO corner-only correction v1' else 33
    legal=set(corners())
    covered=set()
    for k,word in cert['solutions'].items():
        c=bytes.fromhex(k)
        w=[int(m,16) for m in word]
        assert c in legal and c not in covered and len(w)<=limit
        x=c+solved[24:]
        assert play(x,w)==solved
        assert check(x,w,limit)==solved
        covered.add(c)
    missing={bytes.fromhex(k) for k in cert.get('uncovered',[])}
    assert len(missing)==len(cert.get('uncovered',[])) and not (covered & missing)
    assert covered|missing==legal
    n23=sum(len(w)<=23 for w in cert['solutions'].values())
    print(f'Checked {len(covered)} solutions, {n23} within 23 moves; {len(missing)} uncovered.')


if __name__=='__main__':
    main()
