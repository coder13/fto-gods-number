"""Check byte-identical replay artifacts with reused pair preparation."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

import benchmark as B
import producer as R
from dual_replay import DualVerifier


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--pairs',type=int,default=4)
    a=p.parse_args()
    if a.output.exists() or not 1 <= a.pairs <= len(R.PAIRS):
        p.error('fresh output and valid pair count required')
    t=time.perf_counter()
    results=[]
    with tempfile.TemporaryDirectory() as td, DualVerifier(3,reverse_physical=True) as dual:
        d=Path(td)
        binary=d/'scan'
        subprocess.run(['c++','-O3','-std=c++17','-x','c++',
                        str(R.HERE/'scan_replay_fast.cu'),'-o',str(binary)],check=True)
        for pair in range(a.pairs):
            prepared=B.prepare_pair(pair)
            _,_,details=prepared
            _,jobs,_,_=R.PAIRS[pair]
            data=bytearray(b''.join(R.moves+R.frames)+b''.join(R.END.core))
            for face,_,_,rows,edge,trit in details:
                data+=bytes([face])+R.END.trit[trit]+edge+b''.join(rows)
            inp=d/'input';inp.write_bytes(data)
            hits=[d/f'hits-{j}' for j in range(2)]
            env=dict(os.environ);env.pop('FTO_ORBIT_SELECTIVE',None)
            # Batch scanner accepts a manifest, preserving both bank identities.
            manifest=d/'manifest'
            manifest.write_text(''.join(
                f'{inp}\t{j}\t{R.SRC}/g{job[0]}.right\t{hits[j]}\n'
                for j,job in enumerate(jobs)))
            subprocess.run([binary,manifest],env=env,check=True)
            signatures=[]
            seconds=[]
            for reuse in (False,True):
                dest=d/f'{pair}-{int(reuse)}';dest.mkdir()
                if dual.stream.closed:dual.reset()
                start=time.perf_counter()
                keys,_=B.verify_pair(pair,dest,hits,set(),dual=dual,chunk_play=True,
                                     prepared=prepared if reuse else None)
                seconds.append(time.perf_counter()-start)
                signatures.append(tuple(hashlib.sha256(gzip.decompress(
                    (dest/name).read_bytes())).hexdigest() for name in
                    ('verified.tsv.gz','bank0.mask.gz','bank1.mask.gz')))
            if signatures[0]!=signatures[1]:
                raise ValueError(f'pair {pair} differs')
            results.append(dict(pair=pair,positions=len(keys),sha256=signatures[0],
                                reference_seconds=seconds[0],prepared_seconds=seconds[1]))
    report=dict(scope='CPU replay and export only. Both models checked. '
                      'Preparation cost is excluded from the per-pair times.',
                total_seconds=time.perf_counter()-t,pairs=results)
    with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
