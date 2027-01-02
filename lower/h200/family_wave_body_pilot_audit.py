"""Freeze and independently replay a live whole-body trial prefix.

This never changes the worker's files. The frozen inventories bound the
novelty claim; other live workers and unmaterialized certificates are excluded.
"""
import argparse,gzip,hashlib,json,shutil,sys
from collections import Counter
from operator import itemgetter
from pathlib import Path
from time import perf_counter
from extend23 import check
from model import group_actions,require
from global_checker_target_ownership import Canonical

def sha(b):return hashlib.sha256(b).hexdigest()
def pack(p,b):p.write_bytes(gzip.compress(b,mtime=0))
def unpack(p):return gzip.decompress(p.read_bytes())
def complete(b):return b[:b.rfind(b'\n')+1]
def table(raw):
 out={}
 for l in raw.decode().splitlines():
  k,v=l.split();require(k not in out,'duplicate row');out[k]=v
 return out

def capture(worker,prior,out):
 out.mkdir(parents=True,exist_ok=False)
 for n in ('targets.tsv','reused.tsv','words.tsv','run.log'):
  raw=(worker/n).read_bytes()
  if n in ('words.tsv','run.log'):raw=complete(raw)
  pack(out/(n+'.gz'),raw)
 for n in ('local-snapshot.json','local-indexed.tsv.gz','local-bundle-manifest.json'):
  shutil.copyfile(prior/n,out/n)
 shutil.copyfile(prior/'fresh/target11-manifest.json.gz',out/'global-universe.json.gz')

def audit(folder):
 t=perf_counter();targets=table(unpack(folder/'targets.tsv.gz'))
 words=table(unpack(folder/'words.tsv.gz'));reused=table(unpack(folder/'reused.tsv.gz'))
 require(not words.keys()&reused.keys(),'reused duplicate')
 require(words.keys()|reused.keys()<=targets.keys(),'unknown witness')
 snapshot=json.loads((folder/'local-snapshot.json').read_text())
 raw=unpack(folder/'local-indexed.tsv.gz')
 require(sha(raw)==snapshot['indexed_sha256'],'indexed digest')
 indexed={bytes.fromhex(l) for l in raw.decode().splitlines()}
 require(len(indexed)==snapshot['indexed_full_states'],'index size')
 raw=(folder/'local-bundle-manifest.json').read_bytes()
 require(sha(raw)==snapshot['bundle_sha256'],'bundle digest')
 can=Canonical()
 bundle={can.key(bytes(24)+bytes.fromhex(v['body']))[0][24:]
         for v in json.loads(raw).values()}
 global_keys=set(json.loads(unpack(folder/'global-universe.json.gz'))['universe'])
 acts=[(itemgetter(*p),c+bytes(196)) for p,c in group_actions()]
 def global_key(x):
  return sha(min(bytes(get(x)).translate(c) for get,c in acts))
 times={};failed=0
 for l in unpack(folder/'run.log.gz').decode().splitlines():
  k,ok,sec=l.split()
  require(k not in times and ok in ('True','False'),'timing row')
  times[k]=(ok=='True',float(sec));failed+=ok=='False'
 seen=set();fresh=0;worker_fresh=0;overlap=Counter();lengths=Counter();records=[]
 replay_start=perf_counter()
 for k,w in sorted((words|reused).items()):
  x=bytes.fromhex(targets[k]);require(len(x)==60 and sha(x)==k,'target digest')
  path=tuple(int(c,16) for c in w);check(x,path,23)
  canonical,_=can.key(x);require(canonical not in seen,'duplicate orbit');seen.add(canonical)
  flags=(canonical in indexed,canonical[24:] in bundle,global_key(x) in global_keys)
  for label,hit in zip(('indexed','complete_body','global_universe'),flags):overlap[label]+=hit
  overlap['any']+=any(flags);fresh+=not any(flags)
  worker_fresh+=k in words and not any(flags);lengths[len(path)]+=1
  records.append(f'{k}\t{x.hex()}\t{w}\n')
 replay_seconds=perf_counter()-replay_start
 pack(folder/'verified.tsv.gz',''.join(records).encode())
 timed=[v[1] for k,v in times.items() if k in words and v[0]]
 report=dict(targets=len(targets),new_worker_witnesses=len(words),reused=len(reused),
  verified_unique=len(seen),overlap=dict(overlap),fresh_against_frozen_inventories=fresh,
  lengths=dict(sorted(lengths.items())),recorded_success_seconds=sum(timed),
  successful_timing_rows=len(timed),worker_failed_attempts=failed,
  new_worker_fresh_against_frozen=worker_fresh,
  all_recorded_worker_seconds=sum(v[1] for v in times.values()),
  fresh_per_recorded_worker_second=worker_fresh/sum(v[1] for v in times.values()) if times else None,
  replay_seconds=replay_seconds,total_audit_seconds=perf_counter()-t,
  verified_sha256=sha(''.join(records).encode()),
  input_sha256={p.name:sha(p.read_bytes()) for p in sorted(folder.iterdir())
                if p.name not in ('report.json','verified.tsv.gz')},
  scope='Frozen materialized index, complete-body bundle and Global universe only. '
        'Global membership is not proof of prior coverage. Timing excludes worker startup, '
        'untimed successes. Other live inventories are not included.')
 (folder/'report.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report,indent=2))
def main():
 if len(sys.argv)==3 and sys.argv[1]=='audit':
  audit(Path(sys.argv[2]));return
 p=argparse.ArgumentParser()
 p.add_argument('worker',type=Path);p.add_argument('prior',type=Path);p.add_argument('output',type=Path)
 a=p.parse_args();capture(a.worker,a.prior,a.output);audit(a.output)
if __name__=='__main__':main()
