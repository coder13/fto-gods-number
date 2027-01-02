"""Build a deterministic same-body bank from validated TSV receipts."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from cross_body_splice import ledger
from dual_replay import DualVerifier
from model import frames, play


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger',type=Path);p.add_argument('output',type=Path)
    p.add_argument('receipts',type=Path,nargs='+')
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    rows=dict(ledger(a.ledger))
    body=next(iter(rows))[24:]
    for f in a.receipts:
        for line in f.read_text().splitlines():
            h,x,w=line.split()
            x=bytes.fromhex(x);w=tuple(int(c,16) for c in w) if w!='-' else ()
            if (len(x)!=60 or hashlib.sha256(x).hexdigest()!=h or x[24:]!=body
                or len(w)>23 or play(x,w) not in frames):raise ValueError('receipt')
            old=rows.get(x)
            if old is None or (len(w),w)<(len(old),old):rows[x]=w
    with DualVerifier(3,reverse_physical=True) as dual:
        for x,w in rows.items():dual.add(x,w)
        dual.verify()
    raw=''.join(f'{x.hex()}\t{"".join(format(m,"x") for m in w) or "-"}\n'
                for x,w in sorted(rows.items())).encode()
    a.output.write_bytes(gzip.compress(raw,mtime=0))
    print(json.dumps(dict(rows=len(rows),raw_sha256=hashlib.sha256(raw).hexdigest(),
        gzip_sha256=hashlib.sha256(a.output.read_bytes()).hexdigest(),
        inputs=[dict(path=str(f),sha256=hashlib.sha256(f.read_bytes()).hexdigest())
                for f in [a.ledger]+a.receipts]),indent=2))
if __name__=='__main__':main()
