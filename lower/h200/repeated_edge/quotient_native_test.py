"""Verify the production adapter against the reference on frozen witnesses."""
import csv
import gzip
import hashlib
from pathlib import Path
import tarfile

from quotient_audit import EdgeCanonical, key
from quotient_native import NativeCanonical


def test(archive):
    c=EdgeCanonical()
    h=hashlib.sha256()
    count=0
    with NativeCanonical(c.can.group) as native, tarfile.open(archive) as tar:
        assert native.keys([])==[]
        for pair in (0,1,38):
            f=tar.extractfile(f'serial/pair-{pair:02}/verified.tsv.gz')
            with gzip.GzipFile(fileobj=f) as z:
                xs=[bytes.fromhex(row['position']) for row in
                    csv.DictReader((s.decode() for s in z),delimiter='\t')]
            actual=native.keys(xs)
            expected=[key(c,x) for x in xs]
            assert actual==expected
            for k,i,n in actual:
                h.update(k+i.to_bytes(2,'little')+n.to_bytes(2,'little'))
            count+=len(xs)
        try:native.keys([b'x'])
        except ValueError:pass
        else:raise AssertionError('accepted invalid state')
    return count,h.hexdigest()


if __name__=='__main__':
    import sys
    print(test(Path(sys.argv[1])))
