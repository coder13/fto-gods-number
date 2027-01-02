"""Verify splice provenance and replay every witness in both puzzle models."""
import argparse,gzip,json
from collections import Counter,defaultdict
from pathlib import Path
from time import perf_counter
from extend23 import check
from model import play,undo,require
from family_wave_body_pilot_audit import sha,unpack
from global_checker_target_ownership import Canonical
from model import group_actions
from operator import itemgetter

def decode(w):return tuple(int(c,16) for c in w) if w!='-' else ()
def main():
 p=argparse.ArgumentParser()
 p.add_argument('snapshot',type=Path);p.add_argument('closure',type=Path);a=p.parse_args()
 t=perf_counter();base=unpack(a.snapshot/'verified.tsv.gz')
 meta=json.loads((a.snapshot/'report.json').read_text())
 require(sha(base)==meta['verified_sha256'],'base digest')
 report=json.loads((a.closure/'report.json').read_text())
 raw=unpack(a.closure/'added.tsv.gz')
 require(sha(raw)==report['added_sha256'] and sha(base)==report['snapshot_sha256'],'closure digest')
 known={}
 for l in base.decode().splitlines():
  k,x,w=l.split();x=bytes.fromhex(x)
  require(sha(x)==k,'base key');check(x,decode(w));known[k]=(x,decode(w))
 rounds=defaultdict(list)
 for l in raw.decode().splitlines():
  x,w,n,src,pos,width=l.split()
  rounds[int(n)].append((bytes.fromhex(x),decode(w),src,int(pos),int(width)))
 body=next(iter(known.values()))[0][24:];counts=Counter()
 for n,rows in sorted(rounds.items()):
  pending={}
  for x,w,src,pos,width in rows:
   k=sha(x);require(k not in known and k not in pending and x[24:]==body,'new key')
   require(src in known and 1<=width<=report.get('width',5),'source')
   sx,sw=known[src];goal=check(sx,sw);old=tuple(undo(sw));new=tuple(undo(w))
   replacement=len(new)-len(old)+width
   require(0<=pos and pos+width<=len(old) and 0<=replacement<=report.get('width',5),
           'window bounds')
   require(new[:pos]==old[:pos] and new[pos+replacement:]==old[pos+width:],
           'unchanged outside window')
   before=play(goal,old[:pos+width]);after=play(goal,new[:pos+replacement])
   require(before[24:]==after[24:] and before[:24]!=after[:24],'body substitution')
   require(play(goal,new)==x and check(x,w)==goal,'full replay')
   pending[k]=(x,w);counts[n]+=1
  known.update(pending)
 require(len(known)==report['covered'] and sum(counts.values())==report['new'],'count')
 # Compare only additions to the same frozen inventories used for the base.
 can=Canonical()
 indexed={bytes.fromhex(l) for l in unpack(a.snapshot/'local-indexed.tsv.gz').decode().splitlines()}
 bundle_raw=(a.snapshot/'local-bundle-manifest.json').read_bytes()
 require(sha(bundle_raw)==json.loads((a.snapshot/'local-snapshot.json').read_text())['bundle_sha256'],
         'bundle digest')
 bundle={can.key(bytes(24)+bytes.fromhex(v['body']))[0][24:]
         for v in json.loads(bundle_raw).values()}
 global_keys=set(json.loads(unpack(a.snapshot/'global-universe.json.gz'))['universe'])
 acts=[(itemgetter(*p),c+bytes(196)) for p,c in group_actions()]
 basekeys={bytes.fromhex(l.split()[1]) for l in base.decode().splitlines()}
 addedkeys={x for x,_ in known.values()}-basekeys
 overlap=Counter()
 for x in addedkeys:
  key,_=can.key(x)
  flags=(key in indexed,key[24:] in bundle,
         sha(min(bytes(get(x)).translate(c) for get,c in acts)) in global_keys)
  for label,hit in zip(('indexed','complete_body','global_universe'),flags):overlap[label]+=hit
  overlap['any']+=any(flags)
 print(json.dumps(dict(base=meta['verified_unique'],added=sum(counts.values()),
    frozen_overlap=dict(overlap),fresh_against_frozen=len(addedkeys)-overlap['any'],
    by_round=dict(counts),covered=len(known),seconds=perf_counter()-t,
    scope='Dual-model replay and exact source/window provenance; no global credit.'),indent=2))
if __name__=='__main__':main()
