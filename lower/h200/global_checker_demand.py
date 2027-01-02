"""Audit the exact one-class minima and join the two high tails at a common edge."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from io import StringIO
from itertools import product
import json
from pathlib import Path
from random import Random
from subprocess import run
from tempfile import TemporaryDirectory

from extend23 import read_parents
from global_checker_cells import ROOT,TOTAL,HIST
from global_checker_panel_index import act
from global_checker_panel_positive import banks
from global_checker_panels import B_SITES,GROUP,HOME,coupling
from global_checker_route import A,B
from global_checker_same_test import MODEL
from global_checker_strata import ledger
from model import corner_tree,identity,moves,play,require,rotations,solved,step
from pair_minimum import write_actions
from symmetry_census import invert,corners

N=369600
G=11520
MASSES=239500800
OUT=ROOT/'global-checker-demand.json'
SWAP=next(i for i in sorted(HOME) if GROUP[i][0][36] in B_SITES)
SPEC=MODEL+b''.join(GROUP[SWAP])
LABELS=[solved[j] for j in B_SITES[::3]]


def minimum(joint,relative):
    # A single A cannot restore the free edge orbit. Two can.
    return 2 if joint==0 and relative==1 else max(joint,relative)


def audit_moves():
    lift=coupling()
    for paid,free in ((A,B),(B,A)):
        sites=[3*f+i for f in paid for i in range(3)]
        h=bytes(solved[36+i] for i in sites)
        def part(t):
            return bytes(sites.index(t[j]) for j in sites)
        def back(t):
            return bytes(t.index(i) for i in range(12))
        g={x:part(t) for x,t in lift.items()}
        require(len(set(g.values()))==G,'lost orientations')
        orbit=None
        for j,t in enumerate(moves):
            m=part(bytes(i-36 for i in t[36:]))
            q=step(m,back(g[step(solved,t[:24])]))
            if j%8 in free:
                require(q==identity[:12],'free centre change')
                continue
            k={step(p,step(q,back(p))) for p in g.values()}
            if orbit is None: orbit=k
            require(orbit==k and len(k)==320 and
                    all(sum(i!=v for i,v in enumerate(r))==3 for r in k) and
                    h in {step(h,r) for r in k},'incompatible actions')
        for r in rotations:
            require({moves.index(step(bytes(r.index(i) for i in identity),step(moves[j],r)))%8
                     for j in paid}==set(paid),'frame swaps classes')
        def edge(t):
            return bytes(i-24 for i in t[24:36])
        trit=[identity[:12]]
        for j in free:
            trit += [step(t,edge(moves[i])) for t in trit for i in (j,j+8)]
        subgroup={step(t,edge(r)) for t in trit for r in rotations}
        require(len(subgroup)==972 and all(edge(moves[j]) not in subgroup
                for f in paid for j in (f,f+8)),'one-turn return')


def build(folder):
    for tool,src in [('orbits','pair_minimum'),('check','global_checker_demand'),
                     ('join','global_checker_demand_join'),('verify','global_checker_demand_verify')]:
        run(['c++','-O3','-std=c++17',ROOT.parent/(src+'.cpp'),'-o',folder/tool],check=True)
    buf=StringIO()
    write_actions(buf)
    reps=run([folder/'orbits','--edge-census'],input=buf.getvalue().encode(),stdout=-1,check=True).stdout
    result=run([folder/'check',folder/'table'],input=MODEL,stdout=-1,check=True)
    (folder/'test').write_bytes(result.stdout)
    result=run([folder/'join',folder/'table','join'],input=SPEC+reps,stdout=-1,check=True)
    (folder/'full').write_bytes(result.stdout)


def head(lines):
    for j in range(2):
        require(lines[j]=='group '+str(j)+' '+' '.join(map(str,HIST)),'free group census')
    require('edges 348 239500800 128620800' in lines,'edge orbit census')


def query(folder,states):
    p=run([folder/'join',folder/'table','query'],input=SPEC+b''.join(states),stdout=-1,check=True)
    lines=p.stdout.decode().splitlines()
    head(lines)
    values=[tuple(map(int,s.split())) for s in lines[3:]]
    require(len(values)==len(states) and all(len(row)==4 for row in values),'query shape')
    return values


def demand(t):
    a,b,c,d=t
    return minimum(a,b),minimum(c,d)


def calibrate(folder):
    # Replaying ordinary scrambles must respect both costs on every step.
    rng=Random(221201)
    controls=[play(solved,w) for name,w in read_parents(ROOT/'extend23/parents.tsv')]
    examples=dict()
    for batch in banks():
        examples.update(batch)
    base=[play(solved,[rng.randrange(16) for _ in range(rng.randrange(1,64))]) for _ in range(500)]
    base+=[solved]+controls+list(examples)
    states=[t for x in base for t in [x]+[step(x,m) for m in moves+rotations]]
    # At most 8+6 can tie 7+7. Count the extra 8+6 positions whose
    # six is forced by relative centres alone. Check both directions.
    tests=[]
    for f in (1,2,3):
        x=bytearray(solved)
        for i,j in enumerate(B_SITES): x[j]=LABELS[(i//3)^f]
        tests.extend(c+x[24:] for c in corner_tree())
    rows=query(folder,states+tests)
    for j,x in enumerate(base):
        v=rows[29*j]
        if x in examples:
            s=examples[x]
            a,b=demand(v)
            n=sum(i%8 in A for i in s)
            require(a<=n and b<=len(s)-n,'violates replay')
        for m,w in enumerate(rows[29*j+1:29*j+29]):
            if m>=16:
                require(v==w,'frame changed demand')
                continue
            for i,(a,b) in enumerate(zip(v,w)):
                require(abs(a-b)<=int((m%8 in A)==(i<2)),'component skip')
            for i,(a,b) in enumerate(zip(demand(v),demand(w))):
                require(abs(a-b)<=int((m%8 in A)==(i==0)),'demand skip')
    tails=[Counter(v[3] for v in rows[i:i+G]) for i in range(len(states),len(rows),G)]
    require(len(tails)==3 and tails.count(tails[0])==3,'monochromatic relative rows')
    return dict(controls=[list(rows[j*29]) for j in (501,502)],archive=len(examples),
                six_by_corner=[tails[0][i] for i in range(7)],transitions=len(base)*28)


def row(colour,side):
    p,c=GROUP[SWAP] if side else (identity,identity)
    return {p[j]:c.index(LABELS[int(v)]) for j,v in zip(B_SITES,colour,strict=True)}


def inspect(lines,done,export=None):
    # Only 7+7 and 8+6 can reach the maximum. Work on all 7+7 families
    # independently of corner choices, reducing by the edge stabilizer.
    keys={}
    data=[]
    for line in lines[3:-9]:
        kind,*args=line.split()
        if kind=='extreme':
            k,stab,i,j=args
            e=bytes(24+int(x,16) for x in k)
            require(e not in keys,'repeated edge')
            keys[e]=(int(stab),[[],[]],[])
        elif kind=='hist': keys[e][2].append(tuple(map(int,args)))
        else:
            require(kind=='row','record')
            r,d,k=args
            require(sorted(k)==list('000111222333'),'row population')
            if d=='8':
                require(k in ('111000333222','222333000111','333222111000'),'hard pattern')
            keys[e][1][int(r)].append((int(d),k))
    total=0
    hard=0
    for e,(n,entries,hists) in keys.items():
        require(len(hists)==2,'histogram pair')
        for v,h in zip(entries,hists):
            require(len(h)==9 and sum(h)==N and len(set(v))==len(v) and
                    Counter(d for d,k in v)==Counter({7:h[7],8:h[8]}),'tail list')
        if any(h[8] for h in hists):
            require(not all(h[7]+h[8] for h in hists),'8+7')
            hard+=(576//n)*sum(h[8] for h in hists)
            continue
        h=[i for i in range(576) if act(i,24,36)(e)==e]
        require(len(h)==n and all(e<=act(i,24,36)(e) for i in range(576)),'edge stabilizer')
        left,right=([row(k,j) for d,k in v] for j,v in enumerate(entries))
        allrows={bytes(t[i] for i in range(36,60)) for a,b in product(left,right) for t in [a|b]}
        require(len(allrows)==len(left)*len(right),'lost assignments')
        ops=[(i,act(i,36,60)) for i in h]
        while allrows:
            t=allrows.pop()
            images={f(t) for i,f in ops}
            require(images-{t}<=allrows,'orbit missing')
            allrows-=images
            k=min(images)
            j=frozenset(i for i,f in ops if f(k)==k)
            require(len(images)*len(j)==n,'body multiplicity')
            total+=48*G//len(j)
            data.append((e+k,j))
    require(hard==2*2916,'missing eights')
    orders=Counter(len(j) for x,j in data)
    prior=Counter(len(j) for x,j in data if x in done)
    subgroups=Counter(j for x,j in data)
    sym=Counter()
    for j,n in subgroups.items():
        for k,size in invert(j,corners).items():
            sym[len(k)]+=n*size*len(k)*(48//len(j))
    require(sum(v//k for k,v in sym.items())==total and all(v%48==0 for v in sym.values()),
            'corner classes')
    out=''.join(f'{x.hex()}\t{len(j)}\t{int(x in done)}\n' for x,j in sorted(data))
    if export:export.write_text(out)
    return dict(count=len(data),positions=total,orders=dict(sorted(orders.items())),
                complete_overlap=dict(sorted(prior.items())),body_sha256=sha256(out.encode()).hexdigest(),
                state_classes={i:v//48 for i,v in sorted(sym.items()) if v})


def analyze(folder,export=None):
    audit_moves()
    cert=run([folder/'verify',folder/'table'],input=SPEC,stdout=-1,check=True).stdout.decode().splitlines()
    head(cert)
    require(cert[3].startswith('verified 369600 128620800 '),'bad certificate')
    layers=(folder/'test').read_text().splitlines()
    head(layers)
    counts=[int(x.split()[3]) for x in layers[4:]]
    require(len(counts)==9 and sum(counts)==MASSES*N and counts[0]==972,'ring sizes')
    local=list(map(int,layers[2].split()[1:]))
    require(len(local)==7 and sum(local)==N and local[0]==1,'normalized sizes')
    one=[0]*9
    for i,j in product(range(9),range(7)):
        one[minimum(i,j)]+=counts[i]*local[j]*(G//12)
    require(sum(one)==TOTAL and one[0]==G*81,'one-sided sizes')
    checks=calibrate(folder)
    lines=(folder/'full').read_text().splitlines()
    head(lines)
    joint=[list(map(int,x.split()[2:])) for x in lines[-9:]]
    for i in range(9):
        require(lines[-9+i].startswith(f'joint {i} ') and len(joint[i])==9 and
                sum(joint[i])==counts[i]*N*(G//12) and
                all(joint[i][j]==joint[j][i] for j in range(9)),'joint distribution')
    require(joint[8][8]==joint[8][7]==0,'unexpected 15')
    done,snap=ledger(None)
    heavy=inspect(lines,done,export)
    require(heavy['positions']==joint[7][7],'7+7 weighting')
    uplift,rem=divmod(sum(joint[8][:6])*checks['six_by_corner'][6],G)
    require(rem==0,'fractional uplift')
    peak=joint[7][7]+2*(joint[8][6]+uplift)
    return dict(total=TOTAL,table_sha256=sha256((folder/'table').read_bytes()).hexdigest(),
                normalized=local,ring=counts,one_class=one,joint_ring=joint,
                bellman_checks=int(cert[-1].split()[-1]),calibration=checks,peak=peak,
                ring_peak=joint[7][7]+2*joint[8][6],extra_per_side=uplift,
                snapshot=snap['keys_sha256'],seven_seven=heavy)


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--folder',type=Path,help='retain executables and lookup table here (fresh path)')
    p.add_argument('--export',type=Path,help='7+7 body, stabilizer order and completed flag')
    p.add_argument('--emit',type=Path,help='save a fresh report in place of comparison')
    args=p.parse_args()
    with TemporaryDirectory() as tmp:
        folder=args.folder or Path(tmp)
        if args.folder:folder.mkdir(parents=True,exist_ok=False)
        build(folder)
        report=json.dumps(analyze(folder,args.export),indent=2)+'\n'
        if args.emit:args.emit.write_text(report)
        else:require(OUT.read_text()==report,'snapshot changed')
        print(report)


if __name__=='__main__':
    main()
