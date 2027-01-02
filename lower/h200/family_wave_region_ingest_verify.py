"""Replay every region ingest hit in both physical models. Unknowns remain unknown."""
import argparse, gzip, hashlib, json
from collections import Counter
from pathlib import Path
from time import perf_counter
from extend23 import check, rename
from family_wave_mixed_paired import entries
from family_wave_mixed_incidence_verify import mul,inv
from global_checker_route import A,B,End
from model import group_actions,require,undo

def chunks(path,n):
 b=path.read_bytes()
 require(len(b)%n==0,'binary length')
 return [b[i:i+n] for i in range(0,len(b),n)]

def main():
 p=argparse.ArgumentParser()
 for x in ('directory','receipts','hits','controls','report'):p.add_argument(x,type=Path)
 a=p.parse_args();start=perf_counter()
 roots=chunks(a.directory/'roots',60)
 bodies=chunks(a.directory/'bodies',36)
 controls=chunks(a.directory/'controls',36)
 corners=chunks(a.directory/'corners',24)
 sy=group_actions();rows=entries(a.receipts)
 lines=a.receipts.read_text().splitlines()
 ends=[End(A),End(B)]
 ci=[{q[:24]:i for i,q in enumerate(e.core)} for e in ends]
 ti=[{q[24:36]:i for i,q in enumerate(e.trit)} for e in ends]
 sides=[q[120] for q in chunks(a.directory/'syms',121)]
 setup=perf_counter()
 def audit(path,bs):
  seen=set();occ=0;tail=Counter();source=Counter();examples=set();best={}
  for line in path.read_text().splitlines():
   b,c,r,s,u,v=map(int,line.split());occ+=1
   x=roots[r];p,col=sy[s];side=sides[s];e=ends[side]
   from model import step
   xx=step(col,step(x,p))
   h=bytes.fromhex(lines[r].split()[4])
   hh=mul(inv(p),mul(h,p))
   g=mul(e.core[u],e.trit[v]);z=corners[c]+bs[b]
   require(mul(z,g)==xx,'full alignment')
   require(mul(x,h)==rows[r][1][0],'source alignment')
   if e.depth[81*u+v]<=10:
    path1=e.path(81*u+v);_,frame,w=rows[r][0]
    solution=path1+rename(p,undo(w));tail['direct']+=1
   else:
    k=mul(g,hh);c1=ci[side].get(k[:24]);t1=ti[side].get(k[24:36])
    require(c1 is not None and t1 is not None,'paired action')
    require(mul(e.core[c1],e.trit[t1])==k and e.depth[81*c1+t1]<=10,'paired radius')
    require(mul(z,k)==step(col,step(rows[r][1][0],p)),'paired alignment')
    _,frame,w=rows[r][1]
    solution=e.path(81*c1+t1)+rename(p,undo(w));tail['paired']+=1
   check(z,solution,23)
   seen.add((b,c));source[r]+=1;examples.add((b,c,r,s))
   candidate=(len(solution),tuple(solution),r,s,u,v)
   if (b,c) not in best or candidate<best[b,c]:best[b,c]=candidate
  return seen,best,dict(occurrences=occ,unique=len(seen),tail_counts=dict(tail),
                   source_blocks=len(source),distinct_alignment_keys=len(examples))
 real,best,rr=audit(a.hits,bodies)
 ctl,_,cc=audit(a.controls,controls)
 expected=[line.split() for line in (a.directory/'controls-expected.tsv').read_text().splitlines()]
 corners_idx={c:i for i,c in enumerate(corners)}
 require(all((i,corners_idx[bytes.fromhex(c)]) in ctl for i,(c,_,_) in enumerate(expected)),
         'planted control missing')
 # Compatible with Global's body-major 1,440-byte masks. Store only positive
 # evidence; a hit without a replayed scramble is never marked proven.
 masks=bytearray(len(bodies)*1440)
 for b,c in real:masks[b*1440+c//8] |= 1<<(c%8)
 prefix=a.report.with_suffix('')
 packed=gzip.compress(masks,mtime=0)
 # Only successful joins are ingested, so seen and proven are identical.
 for status in ('seen','proven'):
  prefix.with_name(prefix.name+'-'+status+'.bin.gz').write_bytes(packed)
 cert=''.join(f'{b}\t{c}\t' + ''.join(format(m,'x') for m in w) +
              f'\t{r}\t{s}\t{u}\t{v}\n'
              for (b,c),(_,w,r,s,u,v) in sorted(best.items()))
 prefix.with_name(prefix.name+'-witnesses.tsv.gz').write_bytes(gzip.compress(cert.encode(),mtime=0))
 result=dict(setup_seconds=setup-start,verification_seconds=perf_counter()-setup,
             target_bodies=len(bodies),target_positions=len(bodies)*len(corners),
             verified=rr,controls=cc,planted_controls_found=len(expected),
             unresolved=len(bodies)*len(corners)-len(real),
             source_sha256=hashlib.sha256(a.receipts.read_bytes()).hexdigest(),
             hits_sha256=hashlib.sha256(a.hits.read_bytes()).hexdigest(),
             proven_mask_sha256=hashlib.sha256(masks).hexdigest(),
             witness_sha256=hashlib.sha256(cert.encode()).hexdigest(),
             scope='Frozen independent region only. Positive witnesses replayed in both models. Missing hits are unresolved.')
 a.report.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
