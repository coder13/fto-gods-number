"""Emit the existing Global packed proof for a complete FTO1 ledger."""
import argparse
import gzip
import hashlib
from pathlib import Path
import sys
import time
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'lower/h200'))
from global_family_verify import source

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    raw=gzip.decompress(a.ledger.read_bytes()) if a.ledger.suffix=='.gz' else a.ledger.read_bytes()
    body=bytes.fromhex(raw.splitlines()[0].decode().split()[1])
    t=time.perf_counter()
    src=source(body,raw)
    a.output.write_bytes(src)
    print(f'ledger_sha256={hashlib.sha256(raw).hexdigest()} source_sha256={hashlib.sha256(src).hexdigest()} generation_s={time.perf_counter()-t:.3f}')
