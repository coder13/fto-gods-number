"""Compare repeated cold source generation with a persistent local producer."""
import argparse, json, platform, shutil, subprocess, tempfile, time
from pathlib import Path
import benchmark as B

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    p.add_argument('--cycles',type=int,default=1);a=p.parse_args()
    if a.cycles<1:p.error('positive cycles required')
    pairs=[0,1,38]
    ids=[[j[0] for j in B.R.PAIRS[i][1]] for i in pairs]
    model=B.ROOT.parents[1]/'data/family-wave/strip/gpu/pipeline/model'
    control=model.with_name('control')
    runs=[]
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp);tools=root/'tools';tools.mkdir()
        compile_s=B.compile_tools(tools,False)
        src=tools/'generator-source'
        shutil.copyfile(B.HERE/'source_stream.cpp',src/'source_stream.cpp')
        B.command(['c++','-O3','-std=c++17','-pthread','-I',B.ROOT,
                   src/'source_stream.cpp','-o',tools/'stream'])
        for cycle in range(a.cycles):
            for persistent in ([False,True] if cycle%2==0 else [True,False]):
                prefix=root/'g';requests=[];t=time.perf_counter()
                proc=None
                def start():
                    proc=subprocess.Popen([str(tools/'stream'),str(model),str(control),str(prefix)],
                        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
                    if proc.stdout.readline().strip()!='READY':raise RuntimeError('producer startup')
                    return proc
                try:
                    for group in ids:
                        q=time.perf_counter()
                        if proc is None:proc=start()
                        ready=time.perf_counter()
                        proc.stdin.write(' '.join(map(str,group))+'\n');proc.stdin.flush()
                        if proc.stdout.readline().strip()!=f'DONE {len(group)}':
                            raise RuntimeError('producer request')
                        generated=time.perf_counter();size=0
                        for i in group:
                            path=Path(str(prefix)+str(i)+'.right')
                            assert B.R.sha(path)==B.SOURCE_HASHES[str(i)],i
                            assert path.stat().st_size==8*B.R.BY_ID[i]['count']
                            size+=path.stat().st_size;path.unlink()
                        requests.append(dict(ids=group,startup_s=ready-q,generate_s=generated-ready,
                                             hash_and_remove_s=time.perf_counter()-generated,bytes=size))
                        if not persistent:
                            proc.stdin.close();proc.wait(timeout=15);proc.stdout.close();proc=None
                finally:
                    if proc:
                        proc.stdin.close();proc.wait(timeout=15);proc.stdout.close()
                runs.append(dict(cycle=cycle,mode='persistent' if persistent else 'cold-per-pair',
                                 seconds=time.perf_counter()-t,requests=requests))
    report=dict(scope='Same six v2 source lists; right-only generation, strict SHA and length checks; compile excluded',
                platform=platform.platform(),compile_s=compile_s,runs=runs)
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps([{k:r[k] for k in ('mode','seconds')} for r in runs],indent=2))
if __name__=='__main__':main()
