"""Compile and run bounded, exact body projection trace enumeration."""
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import time

import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import moves, step


def enumerate_paths(root, images, depth, node_limit, match_limit=1000000, rule_files=()):
    if len(root)!=36 or not 1<=depth<=9 or node_limit<1 or match_limit<1:
        raise ValueError('bounds')
    # Verify commuting powers before using the trace normal form.
    commute=[[step(moves[i],moves[j])==step(moves[j],moves[i])
              for j in range(8)] for i in range(8)]
    for i in range(16):
        for j in range(16):
            if i%8!=j%8 and commute[i%8][j%8] != (
                step(moves[i],moves[j])==step(moves[j],moves[i])):
                raise ValueError('power commutation')
    ims=sorted(set(images))
    if any(len(x)!=36 for x in ims):raise ValueError('image length')
    start=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='fto-body-paths-') as d:
        d=Path(d);src=Path(__file__).with_name('indexed_body_paths.cpp')
        subprocess.run(['c++','-O3','-std=c++17',str(src),'-o',str(d/'scan')],check=True)
        raw=(b''.join(bytes(j-24 for j in m[24:]) for m in moves)
             +bytes(int(x) for row in commute for x in row)+root
             +struct.pack('<I',len(ims))+b''.join(ims))
        (d/'input').write_bytes(raw)
        extra=[]
        if rule_files:
            tables={5:bytearray(1<<17),6:bytearray(1<<21)}
            for path in rule_files:
                for line in path.read_text().splitlines():
                    u,v=line.split()
                    w=tuple(int(c,16) for c in u)
                    z=tuple(int(c,16) for c in v) if v!='-' else ()
                    if len(w) not in tables:raise ValueError('rule length')
                    rank=lambda a:tuple((m%8,m//8) for m in a)
                    def action(a):
                        x=bytes(range(60))
                        for m in a:x=step(x,moves[m])
                        return x
                    if (len(z),rank(z))>=(len(w),rank(w)) or action(w)!=action(z):
                        raise ValueError('invalid substitution')
                    k=0
                    for m in w:k=(k<<4)|m
                    tables[len(w)][k>>3]|=1<<(k&7)
            (d/'rules').write_bytes(tables[5]+tables[6])
            extra=[str(d/'rules')]
        prep=time.perf_counter()
        with (d/'paths').open('wb') as out:
            r=subprocess.run([str(d/'scan'),str(d/'input'),str(depth),
                              str(node_limit),str(match_limit)]+extra,stdout=out,
                              stderr=subprocess.PIPE,check=False)
        if r.returncode:raise ValueError('native scan failed: '+r.stderr.decode())
        values=list(map(int,r.stderr.split()))
        nodes,matches=values[:2]
        skipped=values[2:]
        paths=[tuple(int(c,16) for c in line.strip())
               for line in (d/'paths').read_text().splitlines()]
        if len(paths)!=matches:raise ValueError('native count')
    return paths,dict(nodes=nodes,matches=matches,skipped_rules=skipped,setup_seconds=prep-start,
                      total_seconds=time.perf_counter()-start)
