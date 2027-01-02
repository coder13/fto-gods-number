"""Run with python3 -B conditional_min.py. Outputs JSON. No pruning or distance claims.

For each corner row, condition on normal walks of length 0..depth mapping
that row to a goal corner. Minimize the average count of matching stickers
on the other 36 sites. A walk matching all stickers contributes 36, but the
converse need not hold for a large total. This is only a candidate ranking.
"""
import gzip
import json
import subprocess
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from corner_walk import ROWS, INDEX
from model import (allow, identity, moves, solved, group_actions, step, play,
                   frames, parity, require, undo, witness)
from run import parse, ways
from pair_minimum import PARTS, COLORS, numerator, tables
from prefix23 import words
from symmetric import orbit, realize
from target_ledger import catalogue_bases

HERE=Path(__file__).resolve().parent
GROUP=group_actions()
PURE=[c for p,c in GROUP if p==identity]
SITES=[orbit(24),*PARTS]
LABELS=[list(range(24,36)),*COLORS]
TARGET=[24,36,39]


def counts(binary,depth):
    data=''.join(' '.join(map(str,v))+'\n' for v in
                 [*moves,*PURE,*frames,allow,*ROWS,*SITES,[depth]])
    output=subprocess.check_output([binary],input=data,text=True)
    v=list(map(int,output.split()))
    require(len(v)==36*len(ROWS),'table size')
    require(sum(v[:12*len(ROWS)])==12*sum(ways(-1,d) for d in range(depth+1)),
            'corner mass')
    return v


def brute(binary):
    # Every forward normal word and every goal frame determines one start.
    expected=[0]*(36*len(ROWS))
    for d in range(4):
        for w in words(d):
            for g in frames:
                x=play(g,undo(w))
                i=INDEX[x[:24]]
                for k,sites in enumerate(SITES):
                    for j,p in enumerate(sites):
                        if x[p]==TARGET[k]:
                            expected[(k*len(ROWS)+i)*12+j]+=1
    require(counts(binary,3)==expected,'depth-three differential')


def partition():
    unseen=set(ROWS)
    reps=[]
    while unseen:
        r=min(unseen)
        images={step(c,step(r,p[:24])) for p,c in GROUP}
        require(images<=unseen,'corner orbit overlap')
        unseen-=images
        reps.append(r)
    require(len(reps)==40,'corner orbit count')
    return reps


def weights(v,reps):
    # A colour map commuting with every move sends label a to its tagged
    # representative. The corresponding transformed corner gives that cost.
    maps=[{a:next(c for c in PURE if c[a]==target) for a in labels}
          for labels,target in zip(LABELS,TARGET)]
    def matrix(r):
        mat={}
        for k,sites in enumerate(SITES):
            for a,c in maps[k].items():
                pos=(k*len(ROWS)+INDEX[step(c,r)])*12
                for j,p in enumerate(sites):
                    mat[p,a]=v[pos+j]
        return mat
    for r in reps:
        m=matrix(r)
        den=sum(m[i,24] for i in SITES[0])
        require(den>0 and all(sum(m[i,a] for a in labels)==den
                for sites,labels in zip(SITES,LABELS) for i in sites),'marginal mass')
        # Check every transported coefficient including palette exchanges.
        # A group action may reorder commuting turns. Do not assume invariance.
        for p,c in GROUP:
            u=matrix(step(c,step(r,p[:24])))
            inv=[p.index(i) for i in range(60)]
            require(all(u[inv[i],c[a]]==w for (i,a),w in m.items()),'transport mismatch')
        yield r,m,den


def best(m,sites,labels,edge):
    # State = mixed-radix vector of multiplicities used, and edge parity.
    base=2 if edge else 4
    dp={(0,0):(0,1,b'')}
    for i in sites:
        nxt={}
        for (used,odd),(cost,n,path) in dp.items():
            for k,a in enumerate(labels):
                unit=base**k
                if used//unit%base==base-1:continue
                parity_bit=((used>>(k+1)).bit_count()&1) if edge else 0
                state=(used+unit,odd^parity_bit)
                value=cost+m[i,a]
                if state not in nxt or value<nxt[state][0]:
                    nxt[state]=(value,n,path+bytes([a]))
                elif value==nxt[state][0]:
                    nxt[state]=(value,nxt[state][1]+n,nxt[state][2])
        dp=nxt
    return dp[base**len(labels)-1,0]


def minimize(r,m,den):
    state=bytearray(r+solved[24:])
    val=0
    ties=1
    for k,(sites,labels) in enumerate(zip(SITES,LABELS)):
        weight,n,path=best(m,sites,labels,k==0)
        val+=weight
        ties*=n
        for i,a in zip(sites,path):state[i]=a
    require(not parity(state[24:36]) and val==sum(m[i,state[i]] for i in range(24,60)),
            'assignment mismatch')
    return Fraction(val,den),bytes(state),ties


def images(body):
    x=solved[:24]+body
    return {step(c,step(x,p[24:])) for p,c in GROUP}


def body_minimum(body,rows):
    # Every orientation of this body against every representative is
    # equivalent to fixing the body and varying the corner over all rows.
    orbit=images(body)
    return min(Fraction(min(sum(m[i,a] for i,a in enumerate(b,24)) for b in orbit),den)
               for r,m,den in rows)


def run(binary):
    from coverage_probe import selected_bodies
    brute(binary)
    reps=partition()
    _,known=selected_bodies()
    selected={i:play(solved,parse(catalogue_bases()[i]))[24:] for i in (146,1157,1176,1245)}
    pair=json.loads((HERE/'results/pair-min-23.json').read_text())['examples']
    require(selected[146] in images(bytes.fromhex(pair[0]['body'])),'146 comparison')
    selected['pair_runner_up']=bytes.fromhex(pair[1]['body'])
    report={}
    for depth in (22,23):
        rows=list(weights(counts(binary,depth),reps))
        ranked=sorted(minimize(*row) for row in rows)
        t=tables(depth)
        def pair_score(body):
            return numerator(body,t)/ways(-1,depth)
        controls=[]
        for i,b in selected.items():
            score=body_minimum(b,rows)
            require(score>=ranked[0][0],'control below minimum')
            controls.append(dict(family=i,min_conditional=float(score),pair=pair_score(b)))
        out=[]
        for score,x,ties in ranked:
            b=x[24:]
            orbit=images(b)
            base=realize(x)
            path=witness(parse(base),x[:24])
            require(play(solved,path)==x,'state replay')
            out.append(dict(corner_index=INDEX[x[:24]],state=x.hex(),conditional=float(score),
                            exact=str(score),ties_for_corner=ties,pair=pair_score(b),
                            body_stabilizer=576//len(orbit),selected=bool(known&orbit),
                            scramble=''.join(format(i,'x') for i in path) if len(out)<5 else None))
        report[depth]=dict(controls=controls,minima=out)
    return report


if __name__=='__main__':
    with TemporaryDirectory(dir=HERE,prefix='conditional_min_') as tmp:
        exe=Path(tmp)/'conditional_min'
        subprocess.run(['c++','-std=c++17','-O3',str(HERE/'conditional_min.cpp'),'-o',str(exe)],
                       check=True)
        print(json.dumps(run(exe),indent=2))
