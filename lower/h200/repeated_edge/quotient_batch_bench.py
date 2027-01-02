"""Compare native and Python full-key quotienting on frozen verified pairs."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import random
import statistics
import struct
import subprocess
import tarfile
import tempfile
import time

from quotient_audit import EdgeCanonical, key


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--rounds',type=int,default=3)
    a=p.parse_args()
    if not 1<=a.rounds<=10:raise ValueError('rounds')
    t=time.perf_counter()
    with tarfile.open(a.archive) as tar:
        xs=[]
        for pair in (0,1,38):
            f=tar.extractfile(f'serial/pair-{pair:02}/verified.tsv.gz')
            with gzip.GzipFile(fileobj=f) as z:
                xs.extend(bytes.fromhex(row['position']) for row in
                          csv.DictReader((s.decode() for s in z),delimiter='\t'))
    if not xs or any(len(x)!=60 for x in xs):raise ValueError('positions')
    read_s=time.perf_counter()-t
    t=time.perf_counter()
    can=EdgeCanonical()
    setup_s=time.perf_counter()-t
    with tempfile.TemporaryDirectory() as d:
        d=Path(d);exe=d/'quotient';groups=d/'groups';states=d/'states';out=d/'out'
        subprocess.run(['c++','-O3','-std=c++17',
                        str(Path(__file__).with_name('quotient_batch.cpp')),
                        '-o',str(exe)],check=True)
        groups.write_bytes(b''.join(p+c for p,c in can.can.group))
        states.write_bytes(b''.join(xs))
        times={'python':[],'native':[]}
        expected=None
        for iteration in range(a.rounds):
            for mode in (('python','native') if iteration%2==0 else ('native','python')):
                t=time.perf_counter()
                if mode=='python':
                    result=b''.join(k+struct.pack('<HH',i,h)
                                    for x in xs for k,i,h in [key(can,x)])
                else:
                    subprocess.run([exe,groups,states,out],check=True,capture_output=True)
                    result=out.read_bytes()
                times[mode].append(time.perf_counter()-t)
                if expected is None:expected=result
                if result!=expected:raise ValueError(f'{mode} differs')
        if len(expected)!=64*len(xs):raise ValueError('output size')
        # Confirm invariance under independent randomly selected paired actions.
        rng=random.Random(230031)
        for i in rng.sample(range(len(xs)),min(64,len(xs))):
            x=can.can.apply(xs[i],rng.randrange(576))
            if key(can,x)[0]!=expected[64*i:64*i+60]:
                raise ValueError('symmetry control')
        states.write_bytes(xs[0]+b'x')
        if subprocess.run([exe,groups,states,out],capture_output=True).returncode==0:
            raise ValueError('truncated input accepted')
    report=dict(rows=len(xs),archive_read_s=read_s,python_setup_s=setup_s,
        seconds=times,median_s={k:statistics.median(v) for k,v in times.items()},
        output_sha256=hashlib.sha256(expected).hexdigest(),
        symmetry_controls=min(64,len(xs)),
        scope='Exact canonical key, chosen symmetry and stabilizer on frozen verified '
              'pairs 00, 01, 38. Timings include native process and file I/O, '
              'exclude archive read, setup and compilation. No new coverage.')
    with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
