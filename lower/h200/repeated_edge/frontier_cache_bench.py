"""Benchmark an experimental token-only source frontier snapshot locally."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from time import perf_counter

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
DATA=ROOT.parents[1]/'data/family-wave/strip/gpu/pipeline'

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for name in ('family_wave_many.cpp','six_lifted_shell.cpp'):
            shutil.copyfile(ROOT/name,d/name)
        source=d/'six_lifted_shell.cpp'
        text=source.read_text()
        old='sort(tmp.begin(),tmp.end(),lessKey);'
        if text.count(old)!=1:raise ValueError('tie break location')
        source.write_text(text.replace(old,'''sort(tmp.begin(),tmp.end(),[](const Lift& a,const Lift& b){
                if(lessKey(a,b))return true;
                if(lessKey(b,a))return false;
                return a.word<b.word;
            });'''))
        shutil.copyfile(HERE/'source_frontier.cpp',d/'source_frontier.cpp')
        t=perf_counter()
        subprocess.run(['c++','-O3','-std=c++17','-pthread','-I',str(ROOT),
                        str(d/'source_frontier.cpp'),'-o',str(d/'stream')],check=True)
        compile_s=perf_counter()-t
        snap=d/'frontier.bin'
        ids=(223564,341135)
        pins=json.loads((HERE/'source-plan-v2.json').read_text())['sha256']
        runs=[]; reference=None; snapshot_sha=None
        for mode in ('make','load','fresh','load'):
            if mode=='load':
                t=perf_counter()
                if sha(snap)!=snapshot_sha:raise ValueError('snapshot digest')
                hash_s=perf_counter()-t
            else:hash_s=0
            t=perf_counter()
            with (d/'stderr').open('ab') as log:
                proc=subprocess.Popen([d/'stream',DATA/'model',DATA/'control',
                    str(d/'g'),mode,snap],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                    stderr=log,text=True)
                if proc.stdout.readline().strip()!='READY':
                    proc.wait();raise ValueError('startup: '+(d/'stderr').read_text()[-2000:])
                ready=perf_counter()-t
                req=perf_counter()
                proc.stdin.write(' '.join(map(str,ids))+'\n');proc.stdin.flush()
                if proc.stdout.readline().strip()!='DONE 2':raise ValueError('request')
                request=perf_counter()-req
                proc.stdin.close()
                if proc.wait()!=0:raise ValueError('process exit')
                proc.stdout.close()
            hashes=[sha(d/f'g{i}.right') for i in ids]
            if any(h!=pins[str(i)] for i,h in zip(ids,hashes)):raise ValueError('pinned output mismatch')
            if mode=='make':snapshot_sha=sha(snap)
            if reference is None:reference=hashes
            elif reference!=hashes:raise ValueError('token mismatch')
            runs.append(dict(mode=mode,startup_s=ready,request_s=request,hash_s=hash_s,hashes=hashes))
        result=dict(scope='Local token generation only. Snapshot is temporary and trusted by digest. '
                    'No GPU or coverage gain measured.',compile_s=compile_s,
                    snapshot_bytes=snap.stat().st_size,snapshot_sha256=sha(snap),ids=ids,runs=runs)
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
