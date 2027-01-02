"""Generate packed Lean bounds for the audited body-6576 splice union."""
import argparse
import gzip
import json
from pathlib import Path

from global_checker_body_trial_lean import render
from global_checker_body_splice_audit import digest
from global_checker_region_ingest import Region
from global_checker_region_neighbors_audit import read_solutions
from model import require


def generate(region,folder):
    data=gzip.decompress((folder/'witnesses.tsv.gz').read_bytes())
    report=json.loads((folder/'report.json').read_text())
    require(digest(data)==report['union_sha256'], 'union digest')
    roots=read_solutions(data.decode())
    require(len(roots)==report['union'], 'union size')
    for state,_ in roots.values():region.locate(state)
    return render(roots, 'Body6576Union')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('union',type=Path)
    p.add_argument('output',type=Path);p.add_argument('--check',action='store_true')
    a=p.parse_args()
    text=generate(Region(a.region),a.union)
    if a.check:require(a.output.read_text()==text,'source mismatch')
    else:
        with a.output.open('x') as f:f.write(text)


if __name__=='__main__':main()
