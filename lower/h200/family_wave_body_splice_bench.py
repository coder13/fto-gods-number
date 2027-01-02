"""Bounded positive-only substitution benchmark on a frozen whole-body audit."""
import argparse,gzip,hashlib,json,os,resource,subprocess,tempfile
from pathlib import Path
from time import perf_counter
from extend23 import check
from model import moves,frames,allow,require
from global_checker_target_ownership import Canonical
from family_wave_body_pilot_audit import sha,unpack

def main():
 p=argparse.ArgumentParser()
 p.add_argument('snapshot',type=Path);p.add_argument('engine',type=Path);p.add_argument('out',type=Path)
 p.add_argument('--sources',type=int,default=256)
 p.add_argument('--offset',type=int,default=0);a=p.parse_args()
 a.out.mkdir(parents=True,exist_ok=False);start=perf_counter()
 raw=unpack(a.snapshot/'verified.tsv.gz')
 meta=json.loads((a.snapshot/'report.json').read_text())
 require(sha(raw)==meta['verified_sha256'],'snapshot digest')
 records=[l.split() for l in raw.decode().splitlines()]
 require(len({x for _,x,_ in records})==len(records),'duplicate state')
 records.sort(key=lambda row:sha(('splice-source-v1:'+row[0]).encode()))
 require(0<a.sources and 0<=a.offset and a.offset+a.sources<=len(records),'source range')
 records=records[a.offset:]+records[:a.offset]
 known={bytes.fromhex(x) for _,x,_ in records}
 body=next(iter(known))[24:];require(all(x[24:]==body for x in known),'one body')
 # A free edge and canonical body make raw corner coordinates unique.
 can=Canonical();key,g=can.key(next(iter(known)))
 require(key[24:]==body and len([i for i,(get,c) in enumerate(can.edge)
       if bytes(get(key)).translate(c)==key[24:36]])==1,'free canonical body')
 require(all(sha(bytes.fromhex(x))==k for k,x,_ in records),'state digest')
 setup=perf_counter()-start;reports=[];previous=set();allrows={}
 with tempfile.TemporaryDirectory(prefix='fto-body-splice-') as td:
  td=Path(td);inp=td/'input'
  inp.write_text('\n'.join([*(m.hex() for m in moves),*(f.hex() for f in frames),
                allow.hex(),str(len(records)),*(x+' '+w for _,x,w in records)])+'\n')
  for width in (3,4,5):
   dest=td/('width'+str(width));t=perf_counter();cpu=resource.getrusage(resource.RUSAGE_CHILDREN)
   proc=subprocess.run(['nice','-n','10',str(a.engine.resolve()),str(inp),
                        str(width),str(a.sources),str(dest)],capture_output=True,text=True,check=True)
   after=resource.getrusage(resource.RUSAGE_CHILDREN)
   native=perf_counter()-t;verify_start=perf_counter();rows={}
   for line in dest.read_text().splitlines():
    x,w,src,pos,n=line.split();x=bytes.fromhex(x);w='' if w=='-' else w
    require(x[24:]==body and x not in known and x not in rows,'new target')
    require(0<=int(src)<a.sources and 1<=int(n)<=width,'source provenance')
    check(x,tuple(int(c,16) for c in w),23)
    rows[x]=(w,int(src),int(pos),int(n))
   verify=perf_counter()-verify_start;current=set(rows)
   require(previous<=current,'nonmonotone substitution coverage')
   new=current-previous
   reports.append(dict(max_segment=width,unique=len(current),incremental=len(new),
    native_wall_seconds=native,native_cpu_seconds=(after.ru_utime+after.ru_stime-
       cpu.ru_utime-cpu.ru_stime),verify_seconds=verify,
    new_per_native_and_verify_second=len(new)/(native+verify),
    native_summary=proc.stdout.strip()))
   out=''.join(f'{x.hex()}\t{w or "-"}\t{src}\t{pos}\t{n}\n'
               for x,(w,src,pos,n) in sorted(rows.items()))
   (a.out/f'width{width}.tsv.gz').write_bytes(gzip.compress(out.encode(),mtime=0))
   previous=current;allrows.update(rows)
 result=dict(source_snapshot_sha256=sha(raw),known=len(known),sources=a.sources,source_offset=a.offset,
  source_selection='sha256(splice-source-v1: + target id) ascending',
  setup_seconds=setup,measurements=reports,total_wall_seconds=perf_counter()-start,
  scope='One frozen body, sampled source scrambles. Native process is single-threaded at '
        'nice +10. Verification replays every result in both models on each width. '
        'Novelty is relative to the snapshot only; other global inventories are excluded. '
        'No whole-body or global coverage claim.')
 (a.out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
