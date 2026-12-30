"""Prepare plans beside the CUDA worker, with an independent local copy.

Both ends run in data/upper, or its equivalent working directory. Blocks
before the handoff may already have been staged by gpu_queue.py. Do not
run two producers over the same active range. Leave the GPU worker and
result fetcher running. Run 'produce' on the GPU host and 'copy' beside
the result fetcher. The short plan limit and database match uniform_blocks.
"""
from argparse import ArgumentParser
from pathlib import Path
from struct import unpack_from
import re
import subprocess as sp
import time

from gpu_queue import digest, remote, wait
from uniform_blocks import BIN, DB, ROOT, block, path, prepare

DB_SHA = '3ab463f800cbb3ccd78c7a721fd9f707150e3995a8e396d782611121dd9168dd'


def check(i, src):
    slots = block(i)
    raw = src.read_bytes()
    assert unpack_from('<III',raw) == (0x31534c50, len(slots), 78975)
    pos = 12 + 78975*4 + 960*12
    for slot in slots:
        key, n = unpack_from('<II', raw, pos)
        assert slot == key and n <= 20
        pos += 8 + 12*n
    assert pos == len(raw)


def publish(i, threads):
    dest = Path(f'r{i}.plans')
    ready = Path(f'r{i}.ready')
    if ready.exists():
        assert digest(dest) == ready.read_text().strip()
    else:
        src = path(i, 'plans')
        if dest.exists():
            # Interrupted after link creation but before the ready marker.
            assert dest.samefile(src)
            check(i,src)
        else:
            prepare(i,threads)
            check(i, src)
            dest.hardlink_to(src)
        tmp = ready.with_suffix('.publishing')
        tmp.write_text(digest(dest)+'\n')
        tmp.replace(ready)
    check(i,dest)
    return digest(dest)


def copy(i, host, folder, idle):
    plan = path(i,'plans')
    prefix = f'cd {folder} && '
    wait(lambda: remote(host,prefix+f'if test -f r{i}.ready; then echo ok; fi') == 'ok',
         idle, 6)
    expected = remote(host,prefix+f'cat r{i}.ready')
    assert re.fullmatch('[a-f0-9]{64}',expected)
    if not plan.exists():
        tmp = plan.with_suffix('.incoming')
        sp.run(['scp','-q',f'{host}:{folder}/{plan.name}',tmp],check=True,timeout=120)
        assert digest(tmp) == expected
        check(i, tmp)
        path(i,'slots').write_text(''.join(f'{s}\n' for s in block(i)))
        tmp.replace(plan)
    check(i, plan)
    assert digest(plan) == expected
    return expected


def free_memory():
    for line in Path('/proc/meminfo').read_text().splitlines():
        if line.startswith('MemAvailable:'):
            return int(line.split()[1]) // 1024
    raise RuntimeError('Linux MemAvailable unavailable')


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['produce','copy'])
    p.add_argument('--first',type=int,required=True)
    p.add_argument('--until',type=int,required=True)
    p.add_argument('--threads',type=int,default=1)
    p.add_argument('--remote')
    p.add_argument('--idle',type=int,default=3600)
    p.add_argument('--min-memory',type=int,default=0,
                   help='wait for this many available MiB before producing a block on Linux')
    a=p.parse_args()
    assert a.min_memory >= 0 and (not a.min_memory or a.action == 'produce')
    assert 0 <= a.first < a.until <= 766 and a.threads > 0 and a.idle > 0
    ROOT.mkdir(exist_ok=True)
    assert digest(Path(DB)) == DB_SHA
    if a.action == 'copy':
        host,folder=a.remote.split(':',1)
        assert re.fullmatch('[a-zA-Z0-9_.@-]+',host) and not host.startswith('-')
        assert re.fullmatch('[a-zA-Z0-9_./-]+',folder)
    else:
        assert BIN.is_file()
    for i in range(a.first,a.until):
        start=time.monotonic()
        if a.action=='produce':
            if a.min_memory:
                wait(lambda: free_memory() >= a.min_memory,a.idle,10)
            h=publish(i,a.threads)
        else:
            for trial in range(5):
                try:
                    h=copy(i,host,folder,a.idle)
                    break
                except (sp.CalledProcessError,sp.TimeoutExpired):
                    if trial==4:
                        raise
                    time.sleep(12)
        print(i,h,round(time.monotonic()-start,2),'seconds',flush=True)


if __name__ == '__main__':
    main()
