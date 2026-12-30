"""Cross-check every all-shape survivor count with the full CUDA kernel.

Run in data/upper while the census is active. Keep the natural corner order
and intersect full masks at every route. The production fast kernel instead
uses reordering and grouped tests before the final intersection.
"""
from hashlib import sha256
import os
from pathlib import Path
import subprocess as sp
from struct import pack
from all_blocks import file
from census32 import wait_for
from rank_checkpoint import batches

HEADER = 12+170783*4+960*12


def compare(groups, index):
    plans = Path(f'secondary{index}.plans')
    data = bytearray()
    expected = []
    for lo,hi in groups:
        key = f'{lo}-{hi}'
        wait_for(file(key,'checked'))
        raw = file(key,'plans').read_bytes()
        counts = file(key,'fast').read_bytes().splitlines()
        assert raw[:12] == pack('<III',0x31534c50,len(counts),170783)
        if not data:
            data.extend(raw[:HEADER])
        assert data[8:HEADER]==raw[8:HEADER]
        data.extend(raw[HEADER:])
        expected.extend(counts)
    data[4:8] = pack('<I',len(expected))
    plans.write_bytes(data)
    audit = sp.check_output(['./sieve',plans,'audit'],
                            env=dict(os.environ,OMP_NUM_THREADS='4')).splitlines()
    assert len(expected)==len(audit)
    for row,reference in zip(audit,expected):
        fields = row.split()
        assert b' '.join(fields[:3]) == reference, (row, reference)
        n,left = map(int,fields[1:3])
        assert len(fields)==3+max(n-1,0)
        if n>1:
            assert int(fields[-1])==left
    h = sha256(b'\n'.join(audit)+b'\n').hexdigest()
    print(groups[0][0],groups[-1][1],'matched',len(expected),'histograms',h,flush=True)
    return len(expected)


if __name__=='__main__':
    assert __debug__
    groups = list(batches(766))
    total = sum(compare(groups[i:i+8],i) for i in range(0,len(groups),8))
    print('matched secondary',len(groups),'groups',total,'slots')
