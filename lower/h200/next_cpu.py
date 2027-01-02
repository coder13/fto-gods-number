"""Arm this checkout for one CPU-assisted A40 target batch. Local state only."""
import argparse
import os
from pathlib import Path
import secrets
from tempfile import NamedTemporaryFile

from run import read,require,sha,write

ROOT=Path(__file__).resolve().parents[2]/'data/target-cpu-next'


def queue(binary):
    raw=binary.read_bytes()
    require(raw[:7]==b'\x7fELF\x02\x01\x01' and raw[18:20]==b'\x3e\x00'
            and b'--in-memory' in raw,'expected the Linux x86-64 target-cpu build')
    ROOT.mkdir(parents=True,exist_ok=True)
    token=secrets.token_hex(16)
    with NamedTemporaryFile(dir=ROOT) as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
        os.link(f.name,ROOT/(token+'.bin'))
    # Refuse to replace an existing request. Acknowledged requests are
    # kept under their own token so they cannot affect a later batch.
    try:
        write(ROOT/'pending.json',dict(token=token,sha256=sha(raw)))
    except FileExistsError:
        (ROOT/(token+'.bin')).unlink()
        raise ValueError('CPU assistance is already queued') from None
    print('queued CPU helper',sha(raw),'bytes',len(raw))


def pending():
    path=ROOT/'pending.json'
    if not path.exists(): return None
    obj=read(path)
    token=obj['token']
    require(isinstance(token,str) and len(token)==32
            and all(c in '0123456789abcdef' for c in token),'CPU request token')
    binary=ROOT/(token+'.bin')
    require(binary.is_file() and not binary.is_symlink(),'missing CPU helper')
    raw=binary.read_bytes()
    require(sha(raw)==obj['sha256'],'changed CPU helper')
    return token,raw


def staged(token,digest):
    # Only archives produced by target_stage with this helper can consume it.
    path=ROOT/(digest+'.json')
    obj=dict(token=token,archive=digest)
    if not path.exists(): write(path,obj)
    require(read(path)==obj,'conflicting CPU stage')


def launched(digest):
    stage=ROOT/(digest+'.json')
    path=ROOT/'pending.json'
    if not stage.is_file() or not path.is_file(): return False
    request=read(path)
    token=request['token']
    if read(stage)!=dict(token=token,archive=digest): return False
    # Local acknowledgement only, after the normal uploader reports success.
    path.rename(ROOT/(digest+'.launched.json'))
    return True


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('binary',type=Path)
    queue(ap.parse_args().binary)
