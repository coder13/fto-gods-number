"""Audit the neighboring-body certificates against complete-body inventories."""
import gzip,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from finalize import canonical,body_actions
from model import corner_tree
from prepare import table
def main():
    p=HERE/'neighbor6576-prefix5'
    prior=HERE.parent/'residual23'
    bundle=json.loads((prior/'local-bundle-manifest.json').read_text())
    bodies={body_actions(bytes.fromhex(v['body']))[0] for v in bundle.values()}
    source=body_actions(table('bodies.tsv')[6576])[0]
    corners=set(corner_tree())
    keys={canonical(bytes.fromhex(v)) for _,v in (l.split() for l in (p/'targets.tsv').read_text().splitlines())}
    print(json.dumps(dict(states=len(keys),overlap_frozen_complete_bodies=sum(
        s[24:] in bodies and s[:24] in corners for s in keys),
        overlap_source_body=sum(s[24:]==source for s in keys)),indent=2))
if __name__=='__main__':main()
