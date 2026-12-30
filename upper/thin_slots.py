"""Apply the all-shape stage directly to low-signature slots in thin32.txt."""
from argparse import ArgumentParser
from pathlib import Path

from all_blocks import audit, run

if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--remote')
    parser.add_argument('--audit', action='store_true')
    parser.add_argument('--low', type=int, default=16)
    parser.add_argument('--high', type=int, default=19)
    parser.add_argument('--limit', type=int, default=200000)
    args = parser.parse_args()
    assert 1 <= args.low <= args.high <= 32 and 1 <= args.limit <= 16000000
    rows = [tuple(map(int, l.split())) for l in Path('thin32.txt').read_text().splitlines()]
    assert len(dict(rows)) == len(rows) == 24623
    slots = [s for s, n in rows if args.low <= n <= args.high]
    group = 'thin19' if (args.low, args.high) == (16, 19) else f'thin{args.low}-{args.high}'
    if not args.audit:
        run(group, slots, args.remote, args.limit)
    audit(group, slots, [], args.limit)
