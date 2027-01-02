"""Check the packed CUDA pass against samples solved by other search paths."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

from long31_batch import DATA, check_gpu, check_replay, require
from long31_pilot import N, ABSENT


def words(path):
    with path.open('rb') as f:
        return [n for n, in struct.iter_unpack('<Q',f.read())]


def collect(samples,runs):
    early=words(samples/'gpu-21/early.bin')
    late=iter(words(samples/'gpu-21/late.bin'))
    gpu=[v if v!=ABSENT else next(late) for v in early]
    require(next(late,None) is None and gpu==words(runs/'s21.brf.bin'),
            'different paths from the two-pass CUDA run')
    print('shape 21 matched the previous CUDA trace for all',N,'rows')
    for line in (runs/'run.log').read_text().splitlines():
        print(line)
        if not line.startswith('shape '):
            continue
        s=int(line.split()[1])
        base=samples/f's{s}'
        outputs=runs/f's{s}.brf'
        cpu=words(base.with_suffix('.bin'))
        packed=words(Path(str(outputs)+'.bin'))
        changed=sum(x!=y for x,y in zip(cpu,packed,strict=True))
        require(len(cpu)==N and all((x>>44&15)==(y>>44&15) for x,y in zip(cpu,packed)),
                'different depths')
        end=Path(str(outputs)+'.end').read_bytes()
        require(end==base.with_suffix('.end').read_bytes(),'different survivors')
        print('survivors',sha256(end).hexdigest(),'other word',changed,'depth changes 0')
        print((runs/f's{s}.replay').read_text().splitlines()[-1])


def verify():
    rows=(DATA/'long31-resident.log').read_text().splitlines()
    require(rows[0]==f'shape 21 matched the previous CUDA trace for all {N} rows','missing trace')
    require(rows[1].startswith(f'resident jobs 3 input {3*N} queue_bytes {24*N} '),'queue size')
    require(len(rows)==11,'incomplete test')
    records={r['shape']:r for r in json.loads((DATA/'long31-sample.json').read_text())}
    tested=set()
    for i in range(2,len(rows),3):
        s=int(rows[i].split()[1])
        left,hits=check_gpu(rows[i],s,N)
        trial=records[s]
        require([int(x.split()[3]) for x in trial['search'][1:]]==hits,'CPU depths')
        require(rows[i+1].startswith('survivors '+trial['hashes']['end']+' other word ') and
                rows[i+1].endswith(' depth changes 0'),'survivor hashes or depth')
        check_replay(rows[i+2],N,left)
        tested.add(s)
    require(tested=={9,14,21},'test shapes')
    print('matched packed CUDA trial with CPU stage counts and survivor hashes on',3*N,'rows')


if __name__=='__main__':
    if len(sys.argv)==3:
        collect(*map(Path,sys.argv[1:]))
    else:
        verify()
