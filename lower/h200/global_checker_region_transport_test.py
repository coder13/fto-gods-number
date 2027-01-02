"""Exercise symmetry transport, repeated input, ordering and provenance audit."""
import gzip
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from extend23 import rename
from global_checker_region_ingest import Region
from global_checker_region_transport import audit, ingest
from global_checker_target_ownership import Canonical
from model import require

ROOT = Path(__file__).resolve().parent/'results/global-checker-target-ownership-v1'


def main():
    region = Region(ROOT/'independent-region')
    can = Canonical()
    source = ROOT/'region64/solutions.tsv'
    rows = source.read_text().splitlines()
    with TemporaryDirectory(prefix='fto-transport-') as tmp:
        tmp = Path(tmp)
        transformed = tmp/'transformed.tsv'
        with transformed.open('w') as f:
            for i,row in enumerate(rows):
                _,raw,w = row.split('\t')
                g = 1+(i*73)%575
                state = can.apply(bytes.fromhex(raw),g)
                word = ''.join(format(m,'x') for m in rename(can.group[g][0],
                                                              [int(c,16) for c in w]))
                f.write('\t'.join((sha256(state).hexdigest(),state.hex(),word))+'\n')
        outside = tmp/'outside.tsv'
        with gzip.open(ROOT/'region-neighbors/outside-solutions.tsv.gz','rt') as f:
            outside.write_text(next(f))
        a,b=tmp/'forward',tmp/'reverse'
        f=ingest(region,[source,transformed,outside,source],a)
        r=ingest(region,[outside,transformed,source],b)
        require(f['proven']==r['proven']==64 and f['mask_sha256']==r['mask_sha256'],
                'union cardinality')
        require(f['provenance_sha256']==r['provenance_sha256'], 'order independence')
        require(f['events'][-1]['new']==0 and f['events'][-1]['duplicates']==64,
                'repeat source')
        require(f['events'][2]['outside']==1, 'outside source')
        for out in (a,b):
            require(audit(region,out,[source,transformed,outside])['verified']==64,
                    'independent audit')
    print('64 transformed witnesses, repeated source, outside target, reverse order and audits passed')


if __name__=='__main__': main()
