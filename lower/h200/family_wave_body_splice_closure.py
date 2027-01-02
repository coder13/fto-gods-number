"""Iterate bounded positive-only substitutions on one frozen full-body ledger."""
import argparse,gzip,json,resource,subprocess,tempfile
from pathlib import Path
from time import perf_counter
from extend23 import check
from model import moves,frames,allow,require
from family_wave_body_pilot_audit import sha,unpack

def main():
 p=argparse.ArgumentParser()
 p.add_argument('snapshot',type=Path);p.add_argument('engine',type=Path);p.add_argument('out',type=Path)
 p.add_argument('--rounds',type=int,default=8)
 p.add_argument('--width',type=int,choices=(5,6),default=5);a=p.parse_args()
 require(1<=a.rounds<=20,'round limit')
 a.out.mkdir(parents=True,exist_ok=False);start=perf_counter()
 raw=unpack(a.snapshot/'verified.tsv.gz')
 require(sha(raw)==json.loads((a.snapshot/'report.json').read_text())['verified_sha256'],
         'snapshot digest')
 known={bytes.fromhex(x):w for _,x,w in (l.split() for l in raw.decode().splitlines())}
 require(len({x[24:] for x in known})==1,'one body')
 body=next(iter(known))[24:];front=set(known);added={};reports=[]
 with tempfile.TemporaryDirectory(prefix='fto-splice-closure-') as td:
  td=Path(td)
  for turn in range(1,a.rounds+1):
   if not front:break
   ordered=sorted(front)+sorted(known.keys()-front);inp=td/f'in{turn}';out=td/f'out{turn}'
   inp.write_text('\n'.join([*(m.hex() for m in moves),*(f.hex() for f in frames),
      allow.hex(),str(len(ordered)),*(x.hex()+' '+known[x] for x in ordered)])+'\n')
   t=perf_counter();u=resource.getrusage(resource.RUSAGE_CHILDREN)
   proc=subprocess.run(['nice','-n','10',str(a.engine.resolve()),str(inp),str(a.width),
                       str(len(front)),str(out)],capture_output=True,text=True,check=True)
   v=resource.getrusage(resource.RUSAGE_CHILDREN);native=perf_counter()-t
   t=perf_counter();new={}
   for l in out.read_text().splitlines():
    x,w,source,pos,width=l.split();x=bytes.fromhex(x);w='' if w=='-' else w
    require(x[24:]==body and x not in known and x not in new,'new position')
    require(0<=int(source)<len(front) and 1<=int(width)<=a.width,'source index')
    check(x,tuple(int(c,16) for c in w),23)
    new[x]=w;added[x]=(w,turn,sha(ordered[int(source)]),int(pos),int(width))
   verify=perf_counter()-t
   reports.append(dict(round=turn,sources=len(front),new=len(new),total=len(known)+len(new),
    native_wall_seconds=native,native_cpu_seconds=v.ru_utime+v.ru_stime-u.ru_utime-u.ru_stime,
    replay_seconds=verify,summary=proc.stdout.strip()))
   known.update(new);front=set(new)
 data=''.join(f'{x.hex()}\t{w or "-"}\t{n}\t{src}\t{pos}\t{width}\n'
              for x,(w,n,src,pos,width) in sorted(added.items()))
 (a.out/'added.tsv.gz').write_bytes(gzip.compress(data.encode(),mtime=0))
 result=dict(snapshot_sha256=sha(raw),width=a.width,initial=len(known)-len(added),new=len(added),
  covered=len(known),uncovered=11520-len(known),rounds=reports,
  added_sha256=sha(data.encode()),total_wall_seconds=perf_counter()-start,
  scope='One body, positive-only. All additions replayed in both models. '
        'No live-inventory overlap check or global proof credit.')
 (a.out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
