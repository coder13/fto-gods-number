"""Bounded 9+22 pilot on a uniform sample of rank-nine slots.

Run from data/upper. All files are under a separate pilot directory.
The 32-move production programs, certificates and mask are read-only.
A missed slot is inconclusive. Sampling never yields a global bound.
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random
import mmap
import os
import shutil
import subprocess as sp
import time

from uniform_blocks import DB
from refine_blocks import validate
from all_blocks import digest
from audit_headers import headers, audit

SRC = Path(__file__).resolve().parent
RANKS = '1025e212f333873a34c91467e1137b0da2ec420b97af439baf83a0f12b927bda'
SEED = 310922
VERSION = 'nine-31'


def compile_nine(root):
    # Use a distinct target directory. Never rewrite a production binary.
    source = root/'src'
    source.mkdir()
    for f in [*SRC.glob('*.rs'), SRC/'Cargo.toml', SRC/'Cargo.lock']:
        shutil.copyfile(f,source/f.name)
    (source/'results').mkdir()
    shutil.copyfile(SRC/'results/targets.txt',source/'results/targets.txt')
    for name,old,new in [
            ('uniform.rs','visit(&ix, file, table.as_ref(), x, 10, &mut out);',
                          'visit(&ix, file, table.as_ref(), x, 9, &mut out);'),
            ('find_routes.rs','self.descend(x, 10, 0, &mut v);','self.descend(x, 9, 0, &mut v);'),
            ('route_audit.rs','self.words[4][(w >> 24) as usize]',
                              'assert!(w < 1u64 << 36);\n        self.words[3][(w >> 24) as usize]')]:
        path = source/name
        text = path.read_text()
        assert text.count(old) == 1
        path.write_text(text.replace(old,new))
        print(name,digest(path))
    directory = source/'target/release'
    sp.run(['cargo','build','-j','3','--locked','--release','--offline','--manifest-path',
            source/'Cargo.toml','--bin','uniform'],check=True)
    deps = directory/'deps'
    lib, = deps.glob('libomelettehedron-*.rlib')
    for name in ('route_audit','find_routes'):
        sp.run(['rustc','--edition=2021','-O','-C','panic=abort','-L',f'dependency={deps}',
                '--extern',f'omelettehedron={lib}',source/(name+'.rs'),'-o',directory/name],check=True)


def pick(total):
    assert 0 < total <= 1_048_576
    path = Path('ranks.bin')
    assert digest(path) == RANKS
    rng = Random(SEED)
    with path.open('rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
        assert len(m) == 1396*2956800//2
        seen = set()
        result = []
        while len(result) < total:
            k = rng.randrange(2*len(m))
            if k not in seen and (m[k//2] >> (4*(k%2))) & 15 == 9:
                seen.add(k)
                result.append(k)
        return result


def test(folder, executables, slots, family, header, cap):
    def f(tag,suffix):
        return folder/f'{tag}.{suffix}'
    def path(suffix):
        return f(family,suffix)
    full = family=='all'
    cmd = [executables/'uniform','--db',DB]+(['--all-shapes'] if full else [])
    path('slots').write_text(''.join(f'{i}\n' for i in slots))
    def run(args,name):
        with path(name).open('wb') as out:
            sp.run(args,check=True,stdout=out)
    run(cmd+['--plans',path('plans'),'--slots',path('slots')],'prep')
    audit(path('plans'),header,len(slots))
    run([executables/'find_routes','2',path('plans'),path('routes')],'find')
    run([executables/'route_audit',path('plans'),path('routes')],'words')
    run(['./sieve',path('plans'),'fast'],'fast')
    rows = [tuple(map(int,x.split())) for x in path('fast').read_text().splitlines()]
    assert [k for k,_,_ in rows]==slots
    assert path('routes').stat().st_size == 5*sum(n for _,n,_ in rows)
    hist = Counter(n for _,n,_ in rows)
    print(family,'plans',digest(path('plans')),'routes',digest(path('routes')))
    print(family,'route counts',sorted(hist.items()))
    print(family,'missing',hist[0],'uniform',sum(v==0 for _,_,v in rows),'of',len(rows))
    # Restrict only how much additional refinement we buy. Never count a
    # skipped survivor as solved. Keep one capture inside the CUDA guard.
    limit = cap
    while sum(v for _,_,v in rows if 0<v<=limit)>15_000_000:
        limit //= 2
    print(family,'limit',limit,'capture',sum(v for _,_,v in rows if 0<v<=limit))
    run(['./sieve',path('plans'),'capture',path('fast'),str(limit),path('pairs')],'capture')
    run(cmd+['--pairs',path('pairs')],'refined')
    validate(family,limit,path=f,slots=slots,family=family,failures=header[0],cap=32 if full else 20)
    return [int(x.split()[0]) for x in path('open').read_text().splitlines()]


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--build', action='store_true')
    p.add_argument('--count',type=int,default=4096)
    p.add_argument('--offset',type=int,default=0)
    p.add_argument('--limit',type=int,default=10000)
    args = p.parse_args()
    assert __debug__ and 0 < args.limit <= 200000 and 0 < args.count <= 32768 and args.offset >= 0
    root = Path(VERSION)
    root.mkdir(exist_ok=True)
    os.environ.update(RAYON_NUM_THREADS='1',OMP_NUM_THREADS='4')
    if args.build:
        compile_nine(root)
        return
    t = time.monotonic()
    folder = root/f'sample-{args.offset}-{args.count}-{args.limit}'
    folder.mkdir()
    slots = pick(args.offset+args.count)[args.offset:]
    print('seed',SEED,'offset',args.offset,'slots',len(slots))
    short,full = headers()
    pending = slots
    for family,header in [('short',short),('all',full)]:
        if pending:
            pending = test(folder,root/'src/target/release',pending,family,header,args.limit)
    print('sample',len(slots),'covered',len(slots)-len(pending),'inconclusive',len(pending),
          'seconds',round(time.monotonic()-t,2))


if __name__ == '__main__':
    main()
