"""Run the two-pass orbit9 reconstruction on a CUDA host, then verify.

Run from a directory with the four binaries. The --source directory has
the original database and five inputs. Each depth writes to its own new
directory. --after waits for a local completion marker before allocating
the GPU. The depth-12 run is a test of this pipeline on a smaller census.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import os
import shutil
import struct
import subprocess as sp
import time

EXPECTED = ('3ab463f800cbb3ccd78c7a721fd9f707150e3995a8e396d782611121dd9168dd',
            'fcfd1982bf856737f31af4425b36e7a5a89e6d9a9cb5d4c4577c43029b664c50')
INPUTS = ['anchors.bin', 'relative.bin', 'near5.bin', 'far5.bin', 'orbit-jumps9.bin']


def digest(path):
    h = sha256()
    with path.open('rb') as f:
        for data in iter(lambda: f.read(1 << 20), b''):
            h.update(data)
    return h.hexdigest()


def memory():
    for line in Path('/proc/meminfo').read_text().splitlines():
        if line.startswith('MemAvailable:'):
            return int(line.split()[1]) // 1024
    raise RuntimeError('Linux memory accounting unavailable')


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--top', type=int, choices=[12, 16], required=True)
    p.add_argument('--after', type=Path)
    p.add_argument('--min-mib', type=int, default=2900)
    p.add_argument('--idle', type=int, default=21600)
    a = p.parse_args()
    assert __debug__ and a.min_mib >= 0 and a.idle > 0
    start = time.monotonic()
    src, out = a.source.resolve(strict=True), a.output.resolve()
    assert not out.exists()
    name = f'open-orbit9-repeat-away-counts{a.top}-96.bin'
    files = [name, name+'.partial']
    for f in INPUTS + files:
        assert (src/f).is_file()
    for f in ['TRACE_SCORES', 'RECOVER_WORDS', 'replay-orbit', 'check_orbit']:
        assert os.access(f, os.X_OK)
    while (a.after and not a.after.is_file()) or memory() < a.min_mib:
        if time.monotonic()-start > a.idle:
            raise TimeoutError('waiting for marker or sufficient available RAM')
        time.sleep(15)
    out.mkdir()
    assert shutil.disk_usage(out).free > 6 * 2**30
    for f in INPUTS:
        (out/f).symlink_to(src/f)
        print(digest(src/f), f, flush=True)
    hashes = tuple(digest(src/f) for f in files)
    if a.top == 16:
        assert hashes == EXPECTED

    verification = time.monotonic()

    def run(cmd, *args):
        before = time.monotonic()
        print('running', cmd, flush=True)
        sp.run([Path(cmd).resolve(), *args], cwd=out, check=True,
               env=dict(os.environ, RAYON_NUM_THREADS='1'))
        print('elapsed_seconds',cmd,args[0],round(time.monotonic()-before,3),flush=True)

    run('replay-orbit', '--relative', 'relative.bin')
    run('TRACE_SCORES', str(a.top))
    for f, h in zip(files, hashes):
        assert digest(out/f) == h
        print(h, f, flush=True)
    with (out/'targets.bin').open('rb') as stream:
        magic, keys, slots, top, count = struct.unpack('<5I', stream.read(20))
    assert (magic, keys, slots, top) == (0x3153434f, 9979200, 96, a.top)
    assert 0 < count <= keys*slots and (out/'targets.bin').stat().st_size == 20 + 4*(keys+count)
    assert shutil.disk_usage(out).free > 2**31 + 4*keys + 12*count
    run('RECOVER_WORDS', str(top))
    assert (out/'words.bin').stat().st_size == 16 + 4*keys + 12*count
    run('replay-orbit', '--depth', str(top), 'words.bin')
    run('check_orbit', 'relative.bin', 'anchors.bin', src/name, 'words.bin')
    for f in ('targets.bin','words.bin'):
        print(digest(out/f), f, flush=True)
    print('verification_seconds',round(time.monotonic()-verification,3),flush=True)
    print('total_seconds_including_wait',round(time.monotonic()-start,3),flush=True)
    print('verified depth', top, flush=True)


if __name__ == '__main__':
    main()
