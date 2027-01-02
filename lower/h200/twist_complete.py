"""Reconstruct the solved-body ledger and replay its 11,520 rows."""
import gzip
from pathlib import Path

from model import require, solved
from run import fmt, parse
from solved_certificate import verified
from solved_body import checked_solved_body
from twist_blocks import TWIST
from twist_meet import check

WORDS = (
    '295ef4d1ad12d1c716ad',
    '52e9f495a95295c76d1a',
    '4e79a0c6f46f6f8261cf',
    '749ea07e7ec7e4821f6c',
)
LEDGER = Path(__file__).resolve().parent/'results/solved-body.txt.gz'


def complete():
    records, _ = verified()
    for word in WORDS:
        require(len(word)==20,'crossing length')
        check(parse(word),20)
    records[TWIST[:24]] = (parse(WORDS[0]),0)
    return ('FTO1 '+solved[24:].hex()+'\n'+
            ''.join(fmt(records[r][0])+'\n' for r in sorted(records))).encode()


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--create',action='store_true')
    args=parser.parse_args()
    data=complete()
    if args.create:
        with LEDGER.open('xb') as f:
            f.write(gzip.compress(data,mtime=0))
    require(gzip.decompress(LEDGER.read_bytes())==data,'changed solved-body ledger')
    print('complete solved body',checked_solved_body(LEDGER)[3:])
