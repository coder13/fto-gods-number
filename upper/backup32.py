"""Stream checkpoints to portable archives while the full census runs.

From data/upper. All short plans and raw results through block 560 already
have matching hashes on the original machine. Preserve every five-byte
entrance word and the later raw refinements before releasing the GPU.
"""
from pathlib import Path
import subprocess as sp
from all_blocks import digest, file
from rank_checkpoint import batches
from route_queue import names
from census32 import wait_for, manifest, SHORT, FULL

ROOT=Path('backup')
GROUPS=list(batches(766))


def archive(lo,hi):
    tag=f'{lo}-{hi}'
    files=[]
    for left,right in GROUPS:
        if not lo<=left<hi:
            continue
        label=f'{left}-{right}'
        mark=file(label,'checked')
        wait_for(mark)
        assert mark.read_text()==manifest(left,right)
        files.append(mark)
        if left>=561:
            files.extend(file(label,x) for x in FULL)
            for i in range(left,right):
                files.extend(Path('uniform-runs')/f'r{i}.{x}' for x in SHORT if x!='plans')
    for name in list(names(hi))[len(list(names(lo))):]:
        mark=Path('certs')/(name+'.verified')
        wait_for(mark)
        words=Path('certs')/(name+'.routes')
        assert mark.read_text().split()[:3]==[name,digest(Path('uniform-runs')/(name+'.plans')),digest(words)]
        files.extend([mark,words])
    part=ROOT/(tag+'.partial')
    out=ROOT/(tag+'.tar.zst')
    if not out.exists():
        sp.run(['tar','--use-compress-program=zstd -q -2 -T1','-cf',part,*files],check=True)
        part.replace(out)
    h=digest(out)
    (ROOT/(tag+'.sha256')).write_text(h+'  '+out.name+'\n')
    print(tag,out.stat().st_size,h,flush=True)


if __name__=='__main__':
    assert __debug__
    ROOT.mkdir(exist_ok=True)
    for i in range(0,len(GROUPS),12):
        group=GROUPS[i:i+12]
        archive(group[0][0],group[-1][1])
