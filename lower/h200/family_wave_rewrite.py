"""Replay body-preserving substitutions, their symmetry images and affected routes."""
import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
import json
import os
from operator import itemgetter
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from audit_rows import corners
from extend23 import check, rename
from family_wave_reach import HERE, R, ROOT, exceptions, initialize
from emit_lean_family import packed
from global_inverse import feed
from model import (allow, frames, group_actions, identity, moves, play, require,
                   rotations, solved, step, undo)
from run import parse, ways


def generate(w, folder, direct):
    def build(name, *flags):
        subprocess.run(['c++','-O3','-std=c++17',*flags,HERE/('family_wave_'+name+'.cpp'),
                        '-o',w/name],check=True)
    build('collisions')
    data=b''.join(moves+rotations)+allow+bytes(int(x in (36,37,38,41)) for x in solved)
    pairs=subprocess.check_output([w/'collisions','6'],input=data,cwd=w)
    require(pairs==(R/'collisions.txt').read_bytes(),'pair counts')
    require((w/'universal.tsv').read_bytes()==(R/'universal.tsv').read_bytes(),'pairs')
    build('rewrite')
    feed(folder,w)
    out=subprocess.check_output([w/'rewrite',R/'reach-priority.tsv','complete.txt','6','82'],cwd=w)
    require(out==(R/'rewrite.tsv').read_bytes(),'replacement results')
    if direct:
        build('rewrite','-DFTO_WAVE_DIRECT')
        other=subprocess.check_output([w/'rewrite',R/'reach-priority.tsv','complete.txt','6','82'],cwd=w)
        require(other==out,'direct and indexed solutions disagree')


def orbit(actions):
    reached={solved[:24]}
    front=reached
    counts=[]
    while front:
        funcs=[itemgetter(*a) for a in actions]
        new={bytes(f(x)) for x in front for f in funcs}-reached
        if not new:break
        counts.append(len(new))
        reached|=new
        front=new
    require(reached==corners(),'incomplete generator orbit')
    return counts


@cache
def colorings(code):
    # Distinct cycles receive one of four labels each, three sites per label.
    if code==-1:
        return 0
    three,two=divmod(code,10)
    one=12-3*three-2*two
    require(three>=0 and one>=0,'bad cycle structure')
    @cache
    def count(left,capacities):
        if not left:
            return int(not any(capacities))
        k=left[0]
        return sum(count(left[1:],capacities[:i]+(n-k,)+capacities[i+1:])
                   for i,n in enumerate(capacities) if n>=k)
    return count((3,)*three+(2,)*two+(1,)*one,(3,)*4)


def pair_census(tests):
    require(colorings(0)==369600 and colorings(20)==240,'colour control')
    totals=[]
    for r in range(2,7):
        numerator=sum(k*colorings(x)*colorings(y) for d,e,x,y,diff,k in tests
                      if d<=r and diff)
        totals.append(numerator)
    require(totals==[4257792000,136249344000,6388147814400,187764312729600,
                     4793605966697472],'weighted pair totals')


def universal():
    raw=(R/'collisions.txt').read_text().splitlines()
    require(int(raw[0].split()[0])==sum(ways(-1,d) for d in range(7)),'normal census')
    tests=[list(map(int,row.split())) for row in raw[1:]]
    pair_census(tests)
    require([(d,e,k) for d,e,x,y,diff,k in tests if not x and not y and diff]==[(6,6,312)],
            'universal count')
    actions=set()
    small=set()
    pairs=(R/'universal.tsv').read_text().splitlines()
    require(len(pairs)==len(set(pairs))==312,'pair uniqueness')
    for row in pairs:
        left,r,right,s=row.split()
        a,b=parse(left),parse(right)
        require(len(a)==len(b)==6 and r==s,'length or frame')
        u,v=play(identity,a),play(identity,b)
        require(u[24:]==v[24:] and u!=v,'site equality')
        p=play(identity,a+undo(b))
        require(p[24:]==identity[24:],'return')
        actions.add(p[:24])
        if (left,right) in [('5bd179','1f953d'),('40c240','a48ca4')]:
            small.add(p[:24])
    require(len(actions)==218 and len(small)==2,'generator count')
    return dict(pairs=len(pairs),actions=len(actions),layers=orbit(actions),
                two_generator_layers=orbit(small))


def certificate(name, answers, budget):
    states=sorted(answers)
    goals=[frames.index(play(x,answers[x])) for x in states]
    cols=',\n'.join(packed(col) for col in zip(*states))
    moves=',\n'.join(packed(col) for col in zip(*(
        bytes(answers[x]).ljust(budget,b'\xff') for x in states)))
    return f"""
def {name} : Batch := ⟨{len(states)}, (fun p => ([{cols}] : List Nat).getD p 0),
  {packed(goals)}, [{moves}]⟩
theorem {name}_valid : good {name} = true := by decide +kernel
theorem {name}_solved (i : Fin {len(states)}) : within (lane {name}.start i.val) {budget} := by
  have h := {name}_valid
  simp only [good,Bool.and_eq_true,decide_eq_true_eq] at h
  exact replayBound {name} h.2 i
#print axioms {name}_solved
"""


def kernel(roots,answers,emit):
    src=("""import Fto.Sliced
namespace Fto.Examples.FamilyWaveRewrite
open Sliced
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
""" + certificate('roots',roots,21)+certificate('targets',answers,23)
         +'end Fto.Examples.FamilyWaveRewrite\n').encode()
    env=dict(os.environ)
    env.setdefault('LEAN_PATH',str(ROOT/'lean/.lake/build/lib/lean'))
    p=subprocess.run(['lean','-j1','--stdin'],input=src,cwd=ROOT/'lean',
                     env=env,capture_output=True)
    log=(p.stdout+p.stderr).decode()
    expected=' '.join(f"'Fto.Examples.FamilyWaveRewrite.{k}_solved' depends on axioms: "
                      "[propext, Classical.choice, Quot.sound]" for k in ('roots','targets'))
    require(p.returncode==0 and ' '.join(log.split())==expected,log[:1500])
    if emit:
        with emit.open('xb') as f:f.write(src)
    return sha256(src).hexdigest()


def replay(plan,emit):
    cs=sorted(corners())
    acts=group_actions()
    rows=[]
    for line in (R/'reach-priority.tsv').read_text().splitlines()[1:]:
        n,_,size,key,indices=line.split()
        b=bytes.fromhex(key)
        reps={cs[int(i)] for i in indices.split(',')}
        stab=[(p,c) for p,c in acts if step(c,step(solved[:24]+b,p[24:]))==b]
        old={step(c,step(x,p[:24])) for x in reps for p,c in stab}
        require(len(reps)==int(n) and len(old)==int(size),'mask size')
        rows.append((b,reps,stab,old,{}))
    keys={b:i for i,(b,*_) in enumerate(rows)}
    lengths=Counter()
    for line in (R/'rewrite.tsv').read_text().splitlines():
        key,index,raw=line.split()
        b=bytes.fromhex(key)
        _,reps,stab,_,hits=rows[keys[b]]
        x=cs[int(index)]
        require(x in reps and x not in hits,'wrong or duplicate hit')
        v=parse(raw)
        check(x+b,v,21)
        lengths[len(v)]+=1
        for p,c in stab:
            z=step(c,step(x+b,p))
            u=rename(p,v)
            check(z,u,21)
            hits.setdefault(z[:24],u)
    answers={}
    affected=closed=0
    for line in plan.read_text().splitlines()[1:]:
        key,missing,*data=line.split()
        b=bytes.fromhex(key)
        links=[tuple(map(int,x.split(','))) for x in data]
        if not any(rows[i][4] for i,a,d,g in links):continue
        residual=None
        proposed={}
        for i,a,d,g in links:
            src,_,_,old,hits=rows[i]
            p,c=acts[g]
            t=step(play(identity,[a,d]),p)
            require(step(c,step(solved[:24]+src,t[24:]))==b,'route body')
            transform=itemgetter(*t[:24])
            tr=c.ljust(256,b'\0')
            image={bytes(transform(x)).translate(tr) for x in old}
            residual=image if residual is None else residual&image
            for x,v in hits.items():
                y=bytes(transform(x)).translate(tr)+b
                proposed[y]=rename(p,[d^8,a^8]+v)
        require(len(residual)==int(missing),'residual')
        count=0
        for y,v in proposed.items():
            if y[:24] in residual:
                check(y,v,23)
                answers[y]=v
                count+=1
        affected+=count>0
        closed+=count==len(residual)
    raw=b''.join(x+bytes(v)+b'\xff' for x,v in sorted(answers.items()))
    roots={x+b:u for b,_,_,_,hits in rows for x,u in hits.items()}
    return dict(lengths=dict(lengths),anchor_rows=sum(len(r[4]) for r in rows),
                anchors=sum(bool(r[4]) for r in rows),affected=affected,
                additional_rows=len(answers),solutions_sha256=sha256(raw).hexdigest(),
                lean_sha256=kernel(roots,answers,emit),
                closed=closed)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--discover',type=Path,help='orbit feed for replaying both searches')
    p.add_argument('--emit',type=Path,help='write verified Lean replay to a new file')
    p.add_argument('--direct',action='store_true',help='also run slower direct segment control')
    args=p.parse_args()
    if args.direct and not args.discover:
        p.error('--direct requires --discover')
    with TemporaryDirectory() as tmp:
        w=Path(tmp)
        initialize(w)
        if args.discover:
            generate(w,args.discover.resolve(),args.direct)
        exceptions(w,None)
        result=json.dumps(dict(universal=universal(),replay=replay(w/'plan',args.emit)),
                          indent=2,sort_keys=True)
        require(result+'\n'==(R/'rewrite.json').read_text(),'updated replay differs')
        print(result)


if __name__=='__main__':
    main()
