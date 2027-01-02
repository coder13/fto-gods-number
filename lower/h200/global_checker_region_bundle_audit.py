"""Verify the frozen region64 and propagated-neighbor certificate bundle."""
import argparse
from hashlib import sha256
import gzip
import json
from pathlib import Path

from global_checker_region_import import convert
from global_checker_region_ingest import Region
from global_checker_region_lean import generate, generate_slack
from global_checker_neighbor_lean import generate as generate_neighbors
from global_checker_region_neighbors_audit import read_solutions
from model import require

ROOT=Path(__file__).resolve().parents[2]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('bundle',type=Path);a=p.parse_args()
    d=a.bundle;r=Region(d/'independent-region');seed=d/'region64';near=d/'region-neighbors'
    targets,converted=convert(r,d/'independent-region/targets.tsv',seed/'framed-scrambles.tsv')
    words=read_solutions((seed/'solutions.tsv').read_text())
    require(words==converted and set(words)==set(targets),'seed conversion')
    mask=bytearray(len(r.bodies)*1440)
    for s,w in words.values():
        b,c=r.locate(s);mask[b*1440+c//8]|=1<<(c%8)
    require(bytes(mask)==gzip.decompress((seed/'proven.bin.gz').read_bytes()),'seed mask')
    old=json.loads((seed/'verified.json').read_text())
    timing=json.loads((seed/'prior-timing.json').read_text())
    require(timing['region_manifest_sha256']==r.manifest_sha,'prior region identity')
    oldmask=gzip.decompress((seed/'verified-proven.bin.gz').read_bytes())
    require(old['target_positions']==len(r.bodies)*11520 and
            old['proven_mask_sha256']==sha256(oldmask).hexdigest() and
            len(oldmask)==len(mask),'prior mask identity')
    overlap=sum((x&y).bit_count() for x,y in zip(mask,oldmask))
    for fn,fn_gen in [('IndependentRegion64.lean',generate),
                      ('IndependentRegionSlack.lean',generate_slack)]:
        text=fn_gen(r,d/'independent-region/targets.tsv',seed/'framed-scrambles.tsv')
        require(text==(ROOT/'lean/Fto/Lower'/fn).read_text(),'generated seed Lean '+fn)
    require(generate_neighbors(near)==
            (ROOT/'lean/Fto/Lower/IndependentNeighbors.lean').read_text(),'generated neighbor Lean')
    result=dict(seed_targets=len(words),prior_faster_mask_overlap=overlap,
                seed_new_vs_faster_mask=len(words)-overlap,
                lean_sources_match=True,
                scope='Source linkage and bitmap audit. Kernel compilation is a separate check.')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
