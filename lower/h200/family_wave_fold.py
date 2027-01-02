"""Rebuild the eight-way join or verify the compact two-panel shift evidence."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess

from family_wave_slice import (FREE, HERE, TOKENS, BUCKETS, SIZE, build, digest, fields, projection,
                               transform_body)
from family_wave_rewrite import packed
from model import ROOT, frames, play, require, undo

SAVED = HERE/'results/family-wave/fold'


def parse(text):
    return [] if text=='-' else [int(m,16) for m in text]


def evidence(d):
    rows, seen = [], set()
    for g in range(2):
        for line in (d/f'proof{g}').read_text().splitlines():
            v,*paths = line.split()
            t = int(v)
            r = (t>>52)&255
            require(t>>60==13 and r<12 and paths and len(paths)%2==0,'record')
            start = [(t>>(4*i))&15 for i in reversed(range(13))]+[0]
            s = play(frames[r],start)
            require(s not in seen,'duplicate')
            seen.add(s)
            rows.append((s,[],undo(start),r))
            for a,b in zip(paths[::2],paths[1::2]):
                q,h = parse(a),parse(b)
                require(len(q)<=13 and len(h)<=11 and all(m%8 in (3,4,6,7) for m in h),'budgets')
                require(play(frames[r],q+h)==s,'alignment')
                rows.append((s,undo(h),undo(q),r))
    require(len(seen)==12352,'entry count')
    return rows


def universal(d):
    from model import identity,allow
    entries = []
    for row in (d/'proof.universal').read_text().splitlines():
        p,q,h = map(parse,row.split())
        require(5<=len(p)<=6 and len(q)<len(p) and p[-1]==0 and p[-2]%8!=7
                and all(allow[16*a+b] for a,b in zip(p,p[1:])),'normal form')
        require(len(h)<=11 and all(m%8 in (3,4,6,7) for m in h),'B suffix')
        require(play(identity,p)==play(identity,q+h),'universal sites')
        entries.append((tuple(p),tuple(q),tuple(h)))
    require(len(entries)==len(set(entries))==1683,'universal count')
    return entries


def universal_lean(d):
    entries = universal(d)
    def pack(rows):
        width=max(map(len,rows))
        return '['+',\n'.join(packed(col) for col in zip(*(
            bytes(x).ljust(width,bytes([255])) for x in rows)))+']'
    src = f"""import Fto.Lower.FamilyWaveFold
namespace Fto.Lower.FamilyWaveFold
open FamilyWaveOffsets
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def rules : Book := ⟨{len(entries)}, {pack([q+h for p,q,h in entries])},
    {pack([undo(p) for p,q,h in entries])}⟩
theorem same : identical rules = true := by decide +kernel
theorem applyShift (i : Fin rules.n) (s : State) :
    run s (rule rules i.val).shortcut = run s (rule rules i.val).original :=
  replace rules same i s
#print axioms applyShift
end Fto.Lower.FamilyWaveFold
"""
    return kernel(src,["'Fto.Lower.FamilyWaveFold.applyShift' depends on axioms: "
                       "[propext, Classical.choice, Quot.sound]"])


def lean(d):
    rows = evidence(d)
    src = """import Fto.Lower.FamilyWaveFold
namespace Fto.Lower.FamilyWaveFold
open Sliced FamilyWaveOffsets
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
"""
    wanted = []
    for budget in (12,13,14):
        group = [(s,u,v,r) for s,u,v,r in rows if max(len(v),12)==budget]
        def columns(j,n):
            seq = (bytes(item[j]).ljust(n,bytes([255])) for item in group)
            return '['+',\n'.join(packed(c) for c in zip(*seq))+']'
        name = f'entry{budget}'
        src += f"""
def {name} : Batch := ⟨{len(group)}, (fun p => ({columns(0,60)} : List Nat).getD p 0),
    {packed([row[3] for row in group])}, {columns(2,budget)}⟩
def offset{budget} : List Nat := {columns(1,11 if budget<14 else 0)}
theorem test{budget} : good (shifted {name} offset{budget}) = true := by decide +kernel
theorem verify{budget} (i : Fin {name}.count) :
    within (run (lane {name}.start i.val) (decode i.val offset{budget})) {budget} :=
  certified {name} offset{budget} test{budget} i
#print axioms verify{budget}
"""
        wanted.append(f"'Fto.Lower.FamilyWaveFold.verify{budget}' depends on axioms: "
                      "[propext, Classical.choice, Quot.sound]")
    src += 'end Fto.Lower.FamilyWaveFold\n'
    return kernel(src,wanted)


def kernel(src,wanted):
    subprocess.run(['lake','build','Fto.Lower.FamilyWaveFold'],cwd=ROOT/'lean',check=True)
    result = subprocess.run(['lake','env','lean','-j1','--stdin'],cwd=ROOT/'lean',
                            input=src,capture_output=True,text=True)
    log = result.stdout+result.stderr
    print(log[:1800],flush=True)
    require(result.returncode==0 and ' '.join(log.split())==' '.join(wanted),'kernel check')
    return sha256(src.encode()).hexdigest()


def verify_keys(d):
    from model import allow,moves,solved,identity,step
    # Remove the B corner action independently of the native order.
    branch = (3,4,6,7)
    left = [j for j in range(36,60) if (j-36)//3 not in branch]
    right = sorted(set(range(36,60))-set(left))
    digit = [0,1,2,0,1,3,2,3]
    todo = [identity]
    back = {}
    perms = [bytes(moves[m][j] if j<24 or j in left else j for j in identity) for m in branch]
    for x in todo:
        key = step(solved,x)[:24]
        if key in back:
            continue
        back[key] = [x.index(j) for j in left+right]
        todo.extend(step(x,p) for p in perms)
    require(len(back)==11520,'B action')
    result = []
    for j in range(2):
        old = {int(s.split()[0]) for s in (SAVED.parent/'offsets'/f'anchor{j}').read_text().splitlines()}
        fresh = set()
        normal = 0
        for line in (d/f'proof{j}').read_text().splitlines():
            token = int(line.split()[0])
            w = [(token>>(4*i))&15 for i in reversed(range(13))]+[0]
            normal += all(allow[16*a+b] for a,b in zip(w,w[1:]))
            s = play(frames[(token>>52)&255],w)
            v = sum(digit[s[k]-36]<<(2*i) for i,k in enumerate(back[s[:24]]))
            require(v not in fresh,'duplicate block')
            fresh.add(v)
        result.append(dict(blocks=len(fresh),normal=normal,overlap=len(fresh&old)))
    return result


def edges():
    seen = set()
    special = []
    for group,token in enumerate(TOKENS):
        n = token>>60
        r = (token&((1<<60)-1))>>(4*n)
        x = play(frames[r],[(token>>(4*j))&15 for j in reversed(range(n))])
        for i,m in enumerate((0,1,2,5,8,9,10,13)):
            for t in product(range(3),repeat=4):
                path = [m]+[f for k,f in zip(t,(3,4,6,7)) for _ in range(k)]
                y = play(x,path)
                orbit = {transform_body(y[24:],g)[:12] for g in range(576)}
                require(min(orbit) not in seen,'edge overlap')
                if len(orbit)!=576:
                    special.append([group,i,list(t),len(orbit)])
                seen.add(min(orbit))
    require(len(seen)==1296 and len(special)==1 and special[0][0:2]==[1,5]
            and special[0][-1]==288,'edge stabilizers')
    return special


def lines(d,name,prefix):
    return [line.split(' elapsed ')[0] for line in (d/(name+'.txt')).read_text().splitlines()
            if line.startswith(prefix+' ')]


def summary(d):
    runs = lines(d,'run','lane')
    require(runs==lines(d,'ref','lane') and len(runs)==48,'direct comparison')
    special = edges()
    old = json.loads((SAVED.parent/'offsets/result.json').read_text())['groups']
    totals = [Counter() for _ in range(3)]
    base = []
    for j,line in enumerate(runs):
        g,i,k = j//24,(j//3)%8,j%3
        row = fields(line)
        require(row.pop('lane')==i and row.pop('stage')==k,'order')
        row.pop('digest')
        require(row['entries']==old[g]['starts'] and row['complete']==row['direct']+row['combined'],'entries')
        require(row['mixed_done']<=row['mixed']<=row['pairs']<=row['blocks'],'pair totals')
        if not k:
            first = row
            if not i:
                require(row['complete']==old[g]['old'] and row['gaps']==old[g]['gaps'],'prior')
        else:
            require(row['blocks']==first['blocks'] and row['complete']>=prev['complete']
                    and row['gaps']<=prev['gaps'],'monotonicity')
        prev = row
        totals[k].update(row)
        if not i and k==2:
            base.append(row)
        if g==1 and i==5 and k==2:
            ambiguous = row['complete']
    trials = [fields(x) for x in lines(d,'receipt','blocks')]
    checks = [fields(x) for x in lines(d,'audit','blocks')]
    keys = verify_keys(d)
    require(len(trials)==len(checks)==2,'scope')
    for a,b,c,p in zip(trials,checks,keys,base):
        require(a['blocks']==p['blocks'] and a['old']==p['complete'] and a['gaps']==p['gaps'],'fold baseline')
        require(a['new']==a['via12']+a['via13']+a['joint']==b['blocks']==c['blocks'],'gains')
        require(a['normal']==c['normal'] and a['joint']==b['multiple'] and b['gaps']==2489*a['new'],'replay')
    rows = evidence(d)
    require(len(rows)==sum(x['blocks']+x['alternatives'] for x in checks),'anchor total')
    extra = sum(x['new'] for x in trials)
    complete = totals[2]['complete']+extra
    endings = {p for p,q,h in universal(d)}
    expanded = {p for p in endings if len(p)==6}
    from model import allow
    expanded.update((m,)+p for p in endings if len(p)==5 for m in range(16) if allow[m*16+p[0]])
    return dict(stages=[dict(x) for x in totals], exceptional_edges=special,
                sufficient_endings=len(endings), sufficient_at_six=len(expanded),
                normalized_probe=[fields(x) for x in lines(d,'probe','length')],
                shifts=trials, checks=checks, keys=keys, verified_entries=len(rows),
                complete=complete, position_orbits_at_least=complete*SIZE-ambiguous*11520//2,
                position_orbits_at_most=complete*SIZE)


def run(d,factors):
    build(d)
    (d/'physical').write_bytes(projection())
    def task(suffix,name,*args):
        exe = d/('fold'+suffix)
        subprocess.run(['c++','-O3','-march=native','-std=c++17','-pthread',
                        HERE/('family_wave_fold'+suffix+'.cpp'),'-o',exe],check=True)
        with (d/(name+'.txt')).open('x') as out:
            print(name,flush=True)
            subprocess.run([exe,d/'model',d/'physical',*args],stdout=out,check=True)
    proof = [d/f'proof{i}' for i in range(2)]
    if factors:
        inputs = [factors/f'g{k}.right' for k in BUCKETS]
        hashes = json.loads((FREE/'result.json').read_text())['factors']
        for path in inputs:
            require(digest(path)==hashes[path.name],'factor list')
        task('','run',*inputs)
        task('_check','ref',*inputs,'8')
        task('_probe','probe',d/'candidates')
        task('_land','receipt',d/'candidates',d/'proof',*inputs)
        for p in proof+[d/'proof.universal']:
            require(p.read_bytes()==(SAVED/p.name).read_bytes(),'witness bytes')
    else:
        for p in proof+[d/'proof.universal']:
            p.write_bytes((SAVED/p.name).read_bytes())
    task('_audit','audit',*proof,d/'proof.universal')
    for key in ('transitions','universal','blocks'):
        require(lines(d,'audit',key)==lines(SAVED,'audit',key),'audit')
    if factors:
        require(summary(d)==summary(SAVED),'full comparison')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--lean',action='store_true')
    ap.add_argument('--run',type=Path,help='new directory for two-model replay')
    ap.add_argument('--factors',type=Path,help='also rerun searches and direct controls from free palette lists')
    args = ap.parse_args()
    require(not args.factors or args.run,'--factors requires --run')
    out = summary(SAVED)
    require(out==json.loads((SAVED/'result.json').read_text()),'saved totals')
    print('complete blocks',out['complete'],'kernel input entries',out['verified_entries'],flush=True)
    if args.run:
        run(args.run.resolve(),args.factors)
    if args.lean:
        require(universal_lean(SAVED)==(SAVED/'universal.sha256').read_text().strip(),'rule digest')
        require(lean(SAVED)==(SAVED/'lean.sha256').read_text().strip(),'kernel input digest')


if __name__=='__main__':
    main()
