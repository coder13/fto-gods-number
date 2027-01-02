"""Render unconditional concrete Lean bounds from indexed transfer receipts."""
import argparse
import gzip
import json
from hashlib import sha256
from pathlib import Path

from global_checker_body_trial_lean import render
from global_checker_index_residual import GAPS
from model import corner_tree, require


def generate(folder, namespace="IndexedTransfer193"):
    raw = gzip.decompress((folder/'transfers.tsv.gz').read_bytes())
    report = json.loads((folder/'report.json').read_text())
    require(sha256(raw).hexdigest() == report['transfers_sha256'], 'receipt digest')
    bodies = [bytes.fromhex(l.split()[0]) for l in GAPS.open()]
    corners = sorted(corner_tree())
    roots = {}
    for line in raw.decode().splitlines():
        r,i,w,*_ = line.split()
        r,i = int(r),int(i)
        require(0 <= r < len(bodies) and 0 <= i < len(corners), 'index range')
        s = corners[i]+bodies[r]
        require(s not in roots, 'duplicate target')
        roots[s] = (s,tuple(int(c,16) for c in w))
    require(len(roots) == report['added'], 'receipt count')
    return render(roots,namespace)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('receipts',type=Path)
    p.add_argument('source',type=Path)
    p.add_argument('--check',action='store_true')
    p.add_argument('--namespace',default='IndexedTransfer193')
    a=p.parse_args()
    text=generate(a.receipts,a.namespace)
    if a.check:
        require(a.source.read_text()==text,'source mismatch')
    else:
        with a.source.open('x') as f:f.write(text)
