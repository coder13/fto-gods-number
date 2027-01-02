"""Verify eight shifted finishes and the normal six-turn colour census."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import argparse
import gzip
import json
import subprocess

from family_wave_fold import parse
from family_wave_slice import FREE, HERE, BUCKETS, SIZE, build, digest, fields, projection
from family_wave_rewrite import packed
from model import ROOT, allow, frames, identity, play, require, undo

SAVED = HERE/'results/family-wave/strip'
FOLD = SAVED.parent/'fold'
LANES = (0,1,2,5,8,9,10,13)


def read_hits(d):
    for g in range(2):
        with gzip.open(d/f'hits{g}.gz','rt') as src:
            for line in src:
                lane,t,*pairs = line.split()
                i,t = int(lane),int(t)
                f = (t>>52)&255
                require(t>>60==13 and f<12 and 0<=i<8 and len(pairs) in (2,4),'entry')
                p = [(t>>(4*j))&15 for j in reversed(range(13))]+[LANES[i]]
                require(all(allow[x*16+y] for x,y in zip(p,p[1:])),'normal')
                for j in range(0,len(pairs),2):
                    q,h = map(parse,pairs[j:j+2])
                    require(8<=len(q)<=13 and p[:8]==q[:8] and len(h)<=11
                            and all(m%8 in (3,4,6,7) for m in h),'shift')
                    yield f,p[:8],p[8:],q[8:],h


def universals(d):
    rows = []
    for line in (d/'all.txt').read_text().splitlines():
        p,*pairs = line.split()
        v=parse(p)
        require(len(v)==6 and v[-1]==0 and len(pairs) in (2,4),'universal')
        for j in range(0,len(pairs),2):
            q,h = map(parse,pairs[j:j+2])
            require(len(q)<=5 and play(identity,v)==play(identity,q+h),'sites')
            rows.append((q+h,undo(v)))
    return rows


def columns(rows,n):
    width=max(len(x[n]) for x in rows)
    paths=(bytes(row[n]).ljust(width,bytes([255])) for row in rows)
    return '['+',\n'.join(packed(col) for col in zip(*paths))+']'


HEADER = """import Fto.Lower.FamilyWaveStrip
namespace Fto.Lower.FamilyWaveStrip
open Sliced FamilyWaveOffsets FamilyWaveFold
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
"""


def pair_source(rows):
    return HEADER+f"""
def evidence : Pair := ⟨{len(rows)}, {packed([row[0] for row in rows])},
  {columns(rows,1)}, {columns(rows,2)}, {columns(rows,3)}, {columns(rows,4)}⟩
theorem valid : agrees evidence = true := by decide +kernel
theorem result (i : Fin evidence.n) :
    within (lane (later evidence) i.val) 14 ∧
    within (run (lane (later evidence) i.val) (undo (decode i.val evidence.shift)))
      {8+max(len(row[3]) for row in rows)} :=
  verify evidence valid i
#print axioms result
end Fto.Lower.FamilyWaveStrip
"""


def rule_source(rows):
    return HEADER+f"""
def rules : Book := ⟨{len(rows)}, {columns(rows,0)}, {columns(rows,1)}⟩
theorem same : identical rules = true := by decide +kernel
theorem result (i : Fin rules.n) (s : State) :
    run s (rule rules i.val).shortcut = run s (rule rules i.val).original :=
  replace rules same i s
#print axioms result
end Fto.Lower.FamilyWaveStrip
"""


def kernel(src):
    start = perf_counter()
    proc = subprocess.run(['lake','env','lean','-j1','--stdin'],cwd=ROOT/'lean',input=src,text=True,capture_output=True)
    log = proc.stdout+proc.stderr
    require(proc.returncode==0 and ' '.join(log.split())==
            "'Fto.Lower.FamilyWaveStrip.result' depends on axioms: [propext, Classical.choice, Quot.sound]",
            log[:1400])
    print('kernel',round(perf_counter()-start,3),flush=True)
    return sha256(src.encode()).hexdigest()


def check_lean(d,width=4096):
    subprocess.run(['lake','build','Fto.Lower.FamilyWaveStrip'],cwd=ROOT/'lean',check=True)
    result={'universal':kernel(rule_source(universals(d)))}
    rows=list(read_hits(d))
    for budget in (12,13):
        group=[row for row in rows if max(4,len(row[3]))==budget-8]
        chunks=[group[j:j+width] for j in range(0,len(group),width)]
        with ThreadPoolExecutor(max_workers=2) as pool:
            result[str(budget)] = list(pool.map(lambda part:kernel(pair_source(part)),chunks))
    return result


def records(d,name,key):
    return [fields(s.split(' elapsed ')[0].split(' prepared ')[0]) for s in
            (d/(name+'.txt')).read_text().splitlines() if s.startswith(key+' ')]


def run(d,factors):
    build(d)
    (d/'physical').write_bytes(projection())
    def task(source,name,*args):
        exe=d/source
        subprocess.run(['c++','-O3','-march=native','-std=c++17','-pthread',
                        HERE/(source+'.cpp'),'-o',exe],check=True)
        with (d/(name+'.txt')).open('x') as out:
            print(name,flush=True)
            subprocess.run([exe,d/'model',d/'physical',*args],stdout=out,check=True)
    proof=[d/f'hits{i}' for i in range(2)]
    if factors:
        inputs=[factors/f'g{k}.right' for k in BUCKETS]
        hashes=json.loads((FREE/'result.json').read_text())['factors']
        for path in inputs:
            require(digest(path)==hashes[path.name],'factor list')
        task('family_wave_fold_probe','probe',d/'candidates')
        require(records(d,'probe','length')==records(FOLD,'probe','length'),'candidate enumeration')
        task('family_wave_strip','census',d/'candidates',d/'book')
        require(digest(d/'book')=='5ca484f3d96ecc622e49d1f0a7fb916573c50921ba594a8fba94941e5bb7623e','table')
        require((d/'book.all').read_bytes()==(SAVED/'all.txt').read_bytes(),'universal')
        task('family_wave_strip_scan','scan',d/'candidates',d/'book',d/'hits',*inputs)
        for file,key in [('census','active'),('scan','mapped'),('scan','lane')]:
            require(records(d,file,key)==records(SAVED,file,key),file)
    for p in proof:
        data=gzip.decompress((SAVED/(p.name+'.gz')).read_bytes())
        if factors:
            require(p.read_bytes()==data,'witness bytes')
        else:
            p.write_bytes(data)
    task('family_wave_strip_audit','audit',SAVED/'all.txt',*proof,FOLD/'proof0',FOLD/'proof1')
    for key in ('transitions','free','blocks','plans'):
        require(records(d,'audit',key)==records(SAVED,'audit',key),'audit')


def summary(d):
    census,=records(d,'census','active')
    mapped,=records(d,'scan','mapped')
    ends=records(FOLD,'probe','length')[-1]['endings']
    require(ends*8==mapped['mapped'] and mapped['tests']==census['boxes'],'census')
    baseline=[r for r in records(FOLD,'run','lane') if r['stage']==2]
    rows=records(d,'scan','lane')
    require(len(rows)==32 and len(baseline)==16,'panel count')
    audit=records(d,'audit','blocks')
    require(len(audit)==2,'audit count')
    totals={k:0 for k in ('blocks','old','checked','new','joint','gaps','repaired')}
    for g,check in enumerate(audit):
        panel=rows[16*g:16*g+16]
        fast=[r for r in panel if r['control']==0]
        slow=[r for r in panel if r['control']==1]
        require(len(fast)==len(slow)==8,'controls')
        for i,(x,y) in enumerate(zip(fast,slow)):
            b=baseline[8*g+i]
            require(x['lane']==y['lane']==b['lane']==i and
                    all(x[k]==y[k] for k in x if k not in ('joint','control')),'control mismatch')
            require((x['blocks'],x['old'],x['gaps'])==(b['blocks'],b['complete'],b['gaps']),'baseline')
            for k in totals:
                totals[k]+=x[k]
        require(sum(x['new'] for x in fast)==check['blocks'] and
                sum(x['joint'] for x in fast)==check['joint'],'certificates')
        if g==1:
            ambiguous=fast[5]['old']+fast[5]['new']
    free,=records(d,'audit','free')
    plans,=records(d,'audit','plans')
    require(free['free']==census['whole'] and
            len(universals(d))==free['free']+free['pairs'],'identity count')
    require(plans['direct']==2489*plans['plans'] and plans['shifted']%32==0,'plan checks')
    entries=sum(1 for _ in read_hits(d))
    require(entries==totals['new']+totals['joint'],'pair count')
    old=json.loads((FOLD/'result.json').read_text())
    require(old['exceptional_edges']==[[1,5,[0,2,2,1],288]] and
            old['stages'][2]['complete']==totals['old'],'old totals')
    gain=totals['new']-sum(x['overlap'] for x in audit)
    complete=old['complete']+gain
    return dict(census=census,possible=ends*369600**2,universal=free,panels=audit,
                scans=totals,verified_pairs=entries,plans=plans,new_beyond_fold=gain,
                complete=complete,position_orbits_at_least=complete*SIZE-ambiguous*5760,
                position_orbits_at_most=complete*SIZE)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run',type=Path,help='replay the saved certificates in a fresh directory')
    ap.add_argument('--factors',type=Path,help='also regenerate the table, scan, controls and certificates')
    ap.add_argument('--lean',action='store_true',help='check identities and entry lengths in Lean')
    args=ap.parse_args()
    require(not args.factors or args.run,'--factors needs --run')
    out=summary(SAVED)
    require(out==json.loads((SAVED/'result.json').read_text()),'saved totals')
    print('complete blocks',out['complete'],'added',out['new_beyond_fold'],flush=True)
    if args.run:
        run(args.run.resolve(),args.factors)
    if args.lean:
        require(check_lean(SAVED)==json.loads((SAVED/'lean.json').read_text()),'Lean input digests')


if __name__=='__main__':
    main()
