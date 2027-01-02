"""One pass per implementation. All input and output hashes come from the Mac."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import statistics
import subprocess
import time

start=time.monotonic()
plan=json.loads(Path('plan.json').read_text())
ids=[str(x['id']) for x in plan]
raw=['g'+i+'.right' for i in ids]
base=['./host','model','physical','candidates','book']
elapsed={}

def run(tag,*args):
    print('start',tag,flush=True)
    begin=time.monotonic()
    with open(tag+'.log','w') as f:
        subprocess.run(args,stdout=f,check=True)
    elapsed[tag]=round(time.monotonic()-begin,5)
    return Path(tag+'.log').read_text().splitlines()

def compile_one(pair):
    name,src=pair
    flags=['nvcc','-arch=sm_86'] if name=='gpu' else ['g++','-pthread','-march=native']
    run('compile_'+name,*flags,'-O3','-std=c++17','family_wave_'+src,'-o',name)

def verify(name,wanted):
    if sha256(Path(name).read_bytes()).hexdigest()!=wanted:
        raise ValueError('wrong hash '+name)

def read_gpu(lines):
    lanes=[];devices=[];detail={}
    replay=0
    for line in lines:
        p=line.split()
        if not p:continue
        if p[0]=='lane':lanes.append(line)
        elif p[0]=='rep':gpu=float(p[-1])
        elif p[0]=='replay_gpu_s':replay=float(p[-1])
        elif p[0]=='device_setup_s':detail['init']=float(p[1])
        elif p[0]=='input':mem=float(p[-1])
        elif p[0]=='finished':
            r=plan[len(devices)]
            if lanes!=r['lanes']:raise ValueError(('lane mismatch',r['id'],lanes[:1]))
            devices.append([float(p[-1]),gpu,replay,mem]);lanes=[];replay=0
    if lanes or len(devices)!=len(plan):raise ValueError('short GPU log')
    detail['device']=devices
    return detail

def bench(name):
    begin=time.monotonic()
    prep=[]
    if name=='baseline':
        lines=run('cpu',*base,'pack',*raw)
        prep=[float(x.split()[-1]) for x in lines if x.startswith('packed ')]
        if len(prep)!=len(raw):raise ValueError('prep')
    inputs=[s+'.packed' for s in raw] if prep else raw
    monitor=subprocess.Popen(['nvidia-smi','--query-gpu=utilization.gpu,memory.used',
                              '--format=csv,noheader,nounits','-lms','100'],stdout=open(name+'.usage','w'))
    try:
        report=read_gpu(run(name,'./gpu',name,*inputs))
    finally:
        monitor.terminate();monitor.wait()
    samples=[list(map(int,line.split(','))) for line in Path(name+'.usage').read_text().splitlines()
             if line.count(',')==1]
    if samples:
        report['usage']=[len(samples),round(statistics.mean(x[0] for x in samples),2),
                         sum(x[0]>=90 for x in samples),max(x[1] for x in samples)]
    hits=[s+'.hits' for s in inputs]
    lines=run(name+'_check',*base,'verify',*hits)
    replay=[float(l.split()[-1]) for l in lines if l.startswith('cert_s ')]
    if len(replay)!=len(raw):raise ValueError('replay')
    checks=[]
    for r,h in zip(plan,hits):
        t=time.monotonic()
        verify(h+'.txt',r['proof'])
        checks.append(round(time.monotonic()-t,5))
    report.update(prep=prep,verification=replay,hashes=checks,wall=round(time.monotonic()-begin,5))
    print('matched',name,json.dumps(report,separators=(',',':')),flush=True)

with ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(compile_one,[('gpu','pipe.cu'),('paths','free_paths.cpp'),('host','pipe_host.cpp'),
                               ('probe','fold_probe.cpp'),('build','strip.cpp')]))
elapsed['compile']=round(time.monotonic()-start,5)
with open('path_times','w') as f:
    t=time.monotonic()
    subprocess.run(['./paths','model','control','g',*ids],stdout=subprocess.DEVNULL,stderr=f,check=True)
    elapsed['generate']=round(time.monotonic()-t,5)
elapsed['per_list_generation']=[float(x.split()[-1]) for x in Path('path_times').read_text().splitlines()
                                if x.startswith('group ')]
if len(elapsed['per_list_generation'])!=len(raw):raise ValueError('factor timings')
t=time.monotonic()
for p,r in zip(raw,plan):verify(p,r['raw'])
elapsed['input_hash']=round(time.monotonic()-t,5)
run('candidate','./probe','model','physical','candidates')
run('lookup','./build','model','physical','candidates','book')
verify('book','5ca484f3d96ecc622e49d1f0a7fb916573c50921ba594a8fba94941e5bb7623e')
run('tables',*base,'init',*raw)
if list(map(int,Path('edgekeys').read_text().split()))!=[r['edge'] for r in plan]:
    raise ValueError('edge mismatch')
elapsed['shared']=round(time.monotonic()-start,5)
# Fast path first, so it does not inherit cached inputs from the baseline.
bench('pipeline')
bench('baseline')
print('timings',json.dumps(elapsed,separators=(',',':')))
print('success_s',round(time.monotonic()-start,5))
