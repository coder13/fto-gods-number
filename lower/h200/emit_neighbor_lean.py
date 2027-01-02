"""Turn a dual-replayed neighbour ledger into a conditional Lean theorem."""
import argparse
from pathlib import Path

from emit_lean_family import generate_body
from ledger import verify
from model import solved


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger',type=Path)
    p.add_argument('output',type=Path)
    a = p.parse_args()
    data = a.ledger.read_bytes()
    record = verify(-1,data)
    body = bytes.fromhex(record[2])
    stem = 'Neighbor' + record[1][:16]
    if any(a.output.glob(stem+'*.lean')):
        raise ValueError('output already exists')
    generate_body(stem,data,a.output,solved[:24]+body,
                  description='neighbour ledger '+record[1])
    print(stem,flush=True)


if __name__ == '__main__':
    main()
