"""Generate packed Lean bounds for a verified body-bridge output."""
import argparse
import gzip
import json
from pathlib import Path

from global_checker_body_recombine import digest
from global_checker_body_trial_lean import render
from global_checker_region_neighbors_audit import read_solutions
from model import require


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--check',action='store_true')
    a=p.parse_args()
    data=gzip.decompress((a.folder/'witnesses.tsv.gz').read_bytes())
    meta=json.loads((a.folder/'report.json').read_text())
    require(digest(data)==meta['witness_sha256'],'witness hash')
    roots=read_solutions(data.decode())
    require(len(roots)==meta['new_targets']>0,'witness count')
    source=render(roots,'Body6576Bridge')
    if a.check:require(a.output.read_text()==source,'source mismatch')
    else:
        with a.output.open('x') as f:f.write(source)


if __name__=='__main__':main()
