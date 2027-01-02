"""Compare buffered and scalar token output with identical pinned source banks."""
import argparse, json, shutil, subprocess, tempfile, time
from pathlib import Path
from frontier_cache_bench import HERE, ROOT, DATA, sha

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path);p.add_argument('--rounds',type=int,default=2)
    p.add_argument('--audit',action='store_true',help='Compare every mapped token with scalar encoding')
    a=p.parse_args()
    if a.output.exists() or not 1<=a.rounds<=5:p.error('fresh output and 1–5 rounds required')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for n in ('family_wave_many.cpp','six_lifted_shell.cpp'):
            shutil.copyfile(ROOT/n,d/n)
        p=d/'six_lifted_shell.cpp';s=p.read_text()
        old='sort(tmp.begin(),tmp.end(),lessKey);'
        if s.count(old)!=1:raise ValueError('tie-break location')
        p.write_text(s.replace(old,'''sort(tmp.begin(),tmp.end(),[](const Lift& a,const Lift& b){
            if(lessKey(a,b))return true;
            if(lessKey(b,a))return false;
            return a.word<b.word;
        });'''))
        shutil.copyfile(HERE/'token_map.hpp',d/'token_map.hpp')
        builds={}
        for mode,src in [('scalar','source_frontier.cpp'),('buffered','source_frontier_buffered.cpp'),('mapped','source_frontier_mapped.cpp')]:
            shutil.copyfile(HERE/src,d/src)
            t=time.perf_counter()
            subprocess.run(['c++','-O3','-std=c++17','-pthread',*(['-DAUDIT_TOKEN_MAP'] if a.audit and mode=='mapped' else []),'-I',str(ROOT),
                            str(d/src),'-o',str(d/mode)],check=True)
            builds[mode]=time.perf_counter()-t
        ids=(223564,341135);snap=d/'frontier.bin'
        pins=json.loads((HERE/'source-plan-v2.json').read_text())['sha256']
        def run(mode,load):
            t=time.perf_counter()
            with (d/'log').open('ab') as log:
                proc=subprocess.Popen([d/mode,DATA/'model',DATA/'control',str(d/'g'),
                    'load' if load else 'make',snap],stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,stderr=log,text=True)
                if proc.stdout.readline().strip()!='READY':
                    proc.wait();raise ValueError('startup')
                startup=time.perf_counter()-t
                t=time.perf_counter()
                proc.stdin.write(' '.join(map(str,ids))+'\n');proc.stdin.flush()
                if proc.stdout.readline().strip()!='DONE 2':
                    proc.wait();raise ValueError((d/'log').read_text()[-1000:])
                request=time.perf_counter()-t
                proc.stdin.close()
                if proc.wait()!=0:raise ValueError('exit')
                proc.stdout.close()
            t=time.perf_counter()
            hashes=[sha(d/f'g{i}.right') for i in ids]
            if hashes!=[pins[str(i)] for i in ids]:raise ValueError(('pinned hash mismatch',mode,hashes))
            return dict(mode=mode,startup_s=startup,request_s=request,hash_s=time.perf_counter()-t,
                        hashes=hashes)
        seed=run('scalar',False)
        snap_hash=sha(snap)
        runs=[]
        for i in range(a.rounds):
            for mode in (('scalar','buffered','mapped') if i%2==0 else ('mapped','buffered','scalar')):
                if sha(snap)!=snap_hash:raise ValueError('snapshot digest')
                runs.append(dict(round=i,**run(mode,True)))
        result=dict(scope='Local CPU source generation only; shared verified frontier, two pinned '
                    'sources. Request includes file writes. No GPU or coverage measurement.',
                    audit=a.audit,builds=builds,seed=seed,snapshot_sha256=snap_hash,runs=runs)
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
