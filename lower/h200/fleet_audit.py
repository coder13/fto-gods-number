"""Replay finished fleet jobs independently on physical stickers."""
import argparse,sys,json,subprocess,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
home=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('root',type=Path)
parser.add_argument('log',type=Path)
parser.add_argument('--seed',type=Path)
parser.add_argument('--completed-only',action='store_true')
args=parser.parse_args()
root,log=args.root,args.log
def audit(key,previous):
    if previous is not None: previous.result()
    i,d=key
    job=root/f'axis{i}.{d}'
    out=job.with_suffix(f'.{d}.tsv')
    tmp=Path(str(out)+'.tmp')
    def run(name,*args):
        return subprocess.check_output([sys.executable,'-B',home/name,*args],text=True)
    if not out.exists():
        params=['--seed',args.seed] if args.seed else []
        msg=run('audit_rows.py',job,'--mode','partial','--output',tmp,*params)
        tmp.replace(out)
        print(key,msg.splitlines()[0],flush=True)
    paths=[root/f'axis{i}.{j}.tsv' for j in range(22,d+1)]
    if all(p.exists() for p in paths) and len({s.split('\t')[0] for p in paths for s in p.read_text().splitlines()})==11520:
        base=json.loads((job/'plan.json').read_text())['body']['base']
        print(key,run('union_check.py',*paths,'--base',base).strip(),flush=True)
seen={}
with ThreadPoolExecutor(10) as pool:
    while True:
        finished=log.with_suffix(".rc").exists()
        for line in log.read_text().splitlines():
            a=line.split()
            if a and (a[0] in ('completed','witnessed') or not args.completed_only and
                      (a[0]=='sufficient' or
                       a[0]=='progress' and len(a)==7 and a[5]=='11520')):
                key=tuple(map(int,a[1:3]))
                if key not in seen:
                    seen[key]=pool.submit(audit,key,seen.get((key[0],key[1]-1)))
        for f in seen.values():
            if f.done(): f.result()
        if finished: break
        time.sleep(10)
    for f in seen.values(): f.result()
