"""Audit first-turn witnesses and reconstruct the six 20-turn tests."""
from hashlib import sha256
import argparse
from tempfile import TemporaryDirectory
from time import perf_counter
from pathlib import Path
from family_wave_seams import A, CS, DATA, R, check, fmt, groups, parse, rename, require, residual, solved, step
from global_return_seam import prepare, reduce_at
from emit_lean_family import packed
from family_wave_reach import ROOT
from model import frames, play
import subprocess
from global_gaps import selected
from model import moves
from neighbor_seeds import canonical, transform_body


def read(path,limit):
    out={}
    for line in path.read_text().splitlines():
        raw,w=line.split()
        x,v=bytes.fromhex(raw),parse(w)
        require(x not in out,'duplicate')
        check(x,v,limit)
        out[x]=v
    return out


def nearby(body):
    seen={body}
    layer={body}
    for _ in range(3):
        layer={canonical(step(solved[:24]+b,m)[24:])[0] for b in layer for m in moves}-seen
        seen.update(layer)
    return seen


def certify(dest,b,paths):
    goals=packed([frames.index(play(c+b,w)) for c,w in zip(CS,paths,strict=True)])
    cols=',\n'.join(packed(col) for col in zip(*(bytes(w).ljust(20,b'\xff') for w in paths),strict=True))
    source=f"""import Fto.Lower.GlobalRadius
namespace Fto.Seams
open Lower
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def base : State := readSite {packed(solved[:24]+b)}
def goals : Nat := {goals}
def turns : List Nat := [{cols}]
theorem valid : Sliced.good ⟨11520, GlobalFamily.rows base, goals, turns⟩ = true :=
  by decide +kernel
theorem cover {{s : State}} (hs : legal s) (h : GlobalRadius.Nearby base 3 s) : within s 23 :=
  GlobalRadius.cover (n:=20) base (by decide +kernel) goals turns valid (by decide) hs h
#print axioms cover
end Fto.Seams
""".encode()
    (dest/'Seams.lean').write_bytes(source)
    run=subprocess.run(['lean','-j1','--stdin'],input=source,cwd=ROOT/'lean',capture_output=True)
    log=(run.stdout+run.stderr).decode()
    require(run.returncode==0 and ' '.join(log.split())==
            "'Fto.Seams.cover' depends on axioms: [propext, Classical.choice, Quot.sound]",log[:1000])
    return sha256(source).hexdigest()


def build(tmp,lean):
    parents=read(R/'seams1.tsv',19)
    hits=read(R/'seams2.tsv',20)
    require(len(parents)==18 and len(hits)==202 and hits.keys()<=set(residual()),'seam totals')
    remain=[g for g in groups()[0]['groups'] if bytes.fromhex(g['parent']) not in parents]
    require(len(remain)==1 and set(residual())-hits.keys()==
            {bytes.fromhex(x) for x in remain[0]['requests']},'remaining requests')
    print('remaining parent',CS.index(bytes.fromhex(remain[0]['parent'])[:24]),flush=True)
    prepare(tmp)
    header,*words=(tmp/'neighbor.txt').read_text().splitlines()
    body=bytes.fromhex(header.split()[1])
    rows=[(c+body,parse(w)) for c,w in zip(CS,words,strict=True)]
    pilot=read(DATA/'global-return-pilot.tsv',21)
    pilot.update(read(DATA/'global-return-extra.tsv',20))
    tasks=selected(DATA/'global-return-next.tsv',200)
    require(set(pilot)=={x for xs in tasks.values() for x in xs},'prior screen')
    old={bytes.fromhex(l.split()[0]) for l in (DATA/'global-return-completed.tsv').read_text().splitlines()}
    union=set()
    for b,reps in tasks.items():
        sym=[a for i,a in enumerate(A) if transform_body(b,i)==b]
        best={}
        def offer(x,v):
            require(x[24:]==b,'wrong destination')
            if len(v)>20:return
            for p,c in sym:
                y=step(c,step(x,p))
                w=rename(p,v)
                if y not in best or (len(w),w)<(len(best[y]),best[y]):
                    best[y]=w
        for i,m in enumerate(moves):
            k,g=canonical(step(solved[:24]+body,m)[24:])
            if k!=b:continue
            p,c=A[g]
            for x,w in rows:
                offer(step(c,step(step(x,m),p)),rename(p,reduce_at(i,w)))
        missing={c+b for c in CS}-best.keys()
        require(missing=={step(c,step(x,p)) for x in reps for p,c in sym},'incorrect gap mask')
        for x in reps:offer(x,pilot[x])
        before=len(best)
        for x in reps:
            if x in hits:offer(x,hits[x])
        print(b.hex()[:24],before,len(best),flush=True)
        if len(best)<len(CS):continue
        paths=[best[c+b] for c in CS]
        for c,w in zip(CS,paths,strict=True):check(c+b,w,20)
        ledger=('FTO1 '+b.hex()+'\n'+''.join(fmt(w)+'\n' for w in paths)).encode()
        dest=tmp/b.hex()
        dest.mkdir()
        (dest/'neighbor.txt').write_bytes(ledger)
        ring=nearby(b)
        print('ledger',sha256(ledger).hexdigest(),'reachable',len(ring),'outside prior',len(ring-old),flush=True)
        union.update(ring)
        if lean:
            print('Lean',certify(dest,b,paths),flush=True)
    print('radius-three union',len(union),'prior',len(old),'overlap',len(union&old),'additional',len(union-old))
    additional=''.join(b.hex()+'\n' for b in sorted(union-old))
    require((len(old),len(union),len(union-old))==(2541,790,672) and
            additional==(R/'seams-additional.txt').read_text(),'changed census')
    (tmp/'additional.txt').write_text(additional)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--lean',action='store_true')
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    t=perf_counter()
    if args.output:
        args.output.mkdir(parents=True)
        build(args.output,args.lean)
    else:
        with TemporaryDirectory() as tmp:build(Path(tmp),args.lean)
    print('elapsed',perf_counter()-t)
