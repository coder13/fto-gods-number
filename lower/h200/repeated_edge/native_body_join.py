"""Generate hash candidates for an exact projected-body join."""
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import group_actions, moves, step


def join(root,bodies,fd,rd,match_limit=1000000):
    if not 0<=fd<=4 or not 0<=rd<=5 or len(root)!=36 or not bodies:
        raise ValueError('bounds')
    t=time.perf_counter()
    actions=group_actions()
    commute=[[step(moves[i],moves[j])==step(moves[j],moves[i])
              for j in range(8)] for i in range(8)]
    for i in range(16):
        for j in range(16):
            if i%8!=j%8 and commute[i%8][j%8]!=(step(moves[i],moves[j])==step(moves[j],moves[i])):
                raise ValueError('commutation')
    raw=(b''.join(bytes(j-24 for j in m[24:]) for m in moves)
         +bytes(int(v) for row in commute for v in row)
         +b''.join(bytes(j-24 for j in p[24:]) for p,c in actions)
         +b''.join(c[24:] for p,c in actions)+root+struct.pack('<I',len(bodies))
         +b''.join(bodies))
    with tempfile.TemporaryDirectory(prefix='fto-body-join-') as d:
        d=Path(d);(d/'input').write_bytes(raw)
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_name('indexed_body_join.cpp')),
                        '-o',str(d/'join')],check=True)
        prep=time.perf_counter()
        with (d/'out').open('wb') as out:
            p=subprocess.run([str(d/'join'),str(d/'input'),str(fd),str(rd),str(match_limit)],
                             stdout=out,stderr=subprocess.PIPE)
        if p.returncode:raise ValueError('native join failed: '+p.stderr.decode())
        nf,nr,records,matches=map(int,p.stderr.split())
        def decode(v,n):return tuple((v>>(4*j))&15 for j in range(n))
        results=[]
        for line in (d/'out').read_text().splitlines():
            r,u,nu,g,v,nv=map(int,line.split())
            results.append((r,decode(u,nu),g,decode(v,nv)))
        if len(results)!=matches:raise ValueError('match count')
    return results,dict(forward_nodes=nf,reverse_nodes=nr,records=records,
                        hash_matches=matches,setup_seconds=prep-t,
                        total_seconds=time.perf_counter()-t)
