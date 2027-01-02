"""Generate one packed Lean certificate batch from aligned mixed receipts."""
import argparse
from collections import defaultdict
from itertools import zip_longest
from pathlib import Path
from model import frames, play, require
from global_checker_corner_audit import B

AF=(0,1,2,5)
BF=(3,4,6,7)


def entry(token,variant):
    token,variant=int(token),int(variant)
    n=token>>60
    r=(token & ((1<<60)-1))>>(4*n)
    require(2<=n<=13 and r<12 and 0<=variant<128,'entry encoding')
    a=(AF if variant<64 else BF)[(variant//8)%4]+8*((variant//32)%2)
    b=AF[variant%4]+8*((variant//4)%2)
    return r,tuple((token>>(4*j))&15 for j in range(n-1,1,-1))+(a,b)


def groups(receipts,paths,*,indexed=False):
    out=defaultdict(list)
    with receipts.open() as a,paths.open() as b:
        for row_id,(line,other) in enumerate(zip_longest(a,b)):
            require(line is not None and other is not None,'row count')
            t,v,u,w,h=line.split()
            t2,v2,u2,w2,route=other.split()
            require((t,v,u,w)==(t2,v2,u2,w2),'row match')
            r,x=entry(t,v)
            s,y=entry(u,w)
            native=tuple(int(c,16) for c in route)
            require(all(m in B for m in native),'B route')
            d=tuple(B.index(m) for m in native)
            require(play(play(frames[r],x),native)==play(frames[s],y),
                    'entry alignment')
            out[r,s,d].append((row_id,x,y) if indexed else (x,y))
    return sorted(out.items())


def lean_batch(r,s,d,rows,namespace="BatchCertificate"):
    n=len(rows)
    def columns(side):
        return [int.from_bytes(bytes(row[side][j] if j<len(row[side]) else 255
                                     for row in rows),'little') for j in range(13)]
    def lst(xs):
        return '['+','.join(map(str,xs))+']'
    u,v=columns(0),columns(1)
    diff=(f'oneTurn {d[0]}' if len(d)==1 else
          'fromTests _ (by decide +kernel)')
    return f"""import Fto.Lower.GlobalCheckerBatch
namespace {namespace}
open Fto Fto.Algebra Fto.Lower.GlobalCheckerBBridge
open Fto.Lower.GlobalCheckerBatch
set_option maxHeartbeats 2000000000
set_option maxRecDepth 30000
set_option exponentiation.threshold 200000
def u : List Nat := [{','.join(hex(x) for x in u)}]
def v : List Nat := [{','.join(hex(x) for x in v)}]
def d : List Shift := {lst(d)}
theorem same : ∀ j : Site, walk {n} {r} (u ++ fixed {n} (d.map bMove)) j.val =
    walk {n} {s} v j.val := by
  decide +kernel
theorem covered (i : Fin {n}) (w : List Shift) :
    within (run (run (Fto.Orbit.frame {r}) (Fto.Lower.FamilyWaveOffsets.decode i.val u))
      (w.map bMove)) 23 := by
  exact coverLane {r} {s} u v d (by decide) (by decide) same ({diff}) i w
end {namespace}
"""


def main():
    p=argparse.ArgumentParser()
    p.add_argument('receipts',type=Path)
    p.add_argument('paths',type=Path)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--group',type=int,default=0)
    p.add_argument('--part',type=int,default=0)
    p.add_argument('--size',type=int,default=256)
    a=p.parse_args()
    require(1<=a.size<=1024 and a.group>=0 and a.part>=0,'batch bounds')
    data=groups(a.receipts,a.paths)
    require(a.group<len(data),'group index')
    (r,s,d),rows=data[a.group]
    rows=rows[a.part*a.size:(a.part+1)*a.size]
    require(rows and not a.output.exists(),'empty batch or output exists')
    a.output.write_text(lean_batch(r,s,d,rows))
    print(f'groups={len(data)} group={a.group} part={a.part} lanes={len(rows)} route={d}')


if __name__=='__main__':
    main()
