"""Disposable A40 benchmark. Run only inside the prepared directory."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import os
import statistics
import subprocess
import time

def run(label,*args):
    start=time.monotonic()
    print('begin',label,flush=True)
    with open(label+'.log','w') as f:
        subprocess.run(args,check=True,stdout=f)
    print('wall_s',label,round(time.monotonic()-start,5),flush=True)

def compile_worker(pair):
    name,suffix=pair
    cuda=name=='device'
    opts=['nvcc','-arch=sm_86'] if cuda else ['g++','-pthread','-march=native']
    src='family_wave_'+suffix+('.cu' if cuda else '.cpp')
    run('compile_'+name,*opts,'-O3','-std=c++17',src,'-o',name)

def check(path):
    digest=sha256(Path(path).read_bytes()).hexdigest()
    if digest!=expected[path]:
        raise ValueError((path,digest,expected[path]))
    print('verified',path,digest,flush=True)

def monitor():
    return subprocess.Popen(['nvidia-smi','--query-gpu=timestamp,utilization.gpu,memory.used',
                             '--format=csv,noheader,nounits','-lms','150'],stdout=open('usage','w'))

def report():
    controls=expected['lanes']
    rows=[]
    times=[]
    for line in Path('compute.log').read_text().splitlines():
        if line.startswith('lane '):
            rows.append(line)
        elif line.startswith('rep '):
            times.append(float(line.split()[-1]))
        else:
            print(line)
        if line.startswith('finished '):
            if rows!=controls[:8]*2 or len(times)!=reps:
                raise ValueError('CPU mismatch '+str(rows[:1])+' vs '+str(controls[:1]))
            print('matched 8 lanes, gpu_ms',times[0],statistics.median(times[1:]),min(times),max(times),len(times))
            rows=[];times=[];controls=controls[8:]
    if controls or times or rows:
        raise ValueError('incomplete scan')
    samples=[list(map(int,x.split(',')[-2:])) for x in Path('usage').read_text().splitlines() if x.count(',')==2]
    if samples:
        print('all_compute_samples',len(samples),'mean_gpu_pct',round(statistics.mean(x[0] for x in samples),2),
              'max_gpu_pct',max(x[0] for x in samples),'max_MiB',max(x[1] for x in samples))
        print('samples',','.join(str(x[0]) for x in samples))

expected=json.loads(Path('expected.json').read_text())
reps=20
inputs=['g248862.right','g99549.right']
packed=[s+'.packed' for s in inputs]
hits=[s+'.hits' for s in packed]
t=time.monotonic()
with ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(compile_worker,[('device','device'),('paths','free_paths'),('pack','device'),
                                  ('probe','fold_probe'),('build','strip')]))
print('compile_total_s',time.monotonic()-t,flush=True)
run('factors','./paths','model','control','g','248862','99549')
for name in inputs:check(name)
run('probe_init','./probe','model','physical','candidates')
run('book_init','./build','model','physical','candidates','book')
check('book')
base=['./pack','model','physical','candidates','book']
run('prepare',*base,'pack',*inputs)
print(Path('prepare.log').read_text())
m=monitor()
try:
    run('compute','./device','tables',*packed,str(reps))
finally:
    m.terminate();m.wait()
report()
run('replay',*base,'verify',*hits)
print(Path('replay.log').read_text())
for name in hits:check(name+'.txt')
print('success_s',round(time.monotonic()-t,4),flush=True)
