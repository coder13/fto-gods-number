"""Generate the K0 graph payload and run its small exact checks."""
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from model import (solved,step,require,moves,tables,
                   rotations,corner_tree)
from six_group_scan import perm,half,census,mul,inv,kmap,G,K,orbit
from six_lifts import normal,translate,pose,pure
from six_supergroup import D,validate

CASES={33:bytes.fromhex('020705060104000307020401060503000004020601030507181920221c1d21231b1f1a1e2626262929292525252a2a2a2b2b2b242424282828272727')}
CASES[1074]=bytes.fromhex('010305070004020606020705040003010503000601070204181920221c1d21231b1f1a1e2525252626262929292828282b2b2b2424242727272a2a2a')
CASES[10493]=bytes.fromhex('010702040503000606000402030507010506020700030104181920221c1d21231a1e1b1f2424242929292626262727272b2b2b2525252a2a2a282828')
PAIRS={33:34,1074:1079,10493:10494}
for i,j in PAIRS.items():CASES[j]=step(CASES[i],D)

def native(u):
    x=step(solved,u[:24])+u[24:36]+bytes(u[i] for i in solved[36:])
    require(perm(x)==u,'failed to decode relabeling')
    return x

def parameters(t=CASES[33]):
    tables()
    validate(t)
    require(all(all(p[j+k]//4==p[j]//4 and p[j+k]%4==(p[j]+k)%4
                    for j in range(0,24,4) for k in range(4))
                for p in moves+rotations),'non-cyclic corner movement')
    a=perm(t)
    L,k,H,l,r=half(a)
    require(len(H)==48 and H==l==r and L<=orbit(t),'not a one-lift direct group')
    require({inv(v) for v in L}==L and mul(a,a) in H,'not reversible')
    require({mul(inv(h),v) for h in H for v in L}==L,'bad target product')
    sites={p for p,c in K if kmap(p,c) in k}
    active=bytes(p in sites for p,c in G)
    require(len(sites)==24 and sum(active)==288 and active[0],'K0 index')
    require({(p,step(d,c)) for p,c in K if p in sites for d in pure}
            =={g for i,g in enumerate(G) if active[i]},'PK0 factorization')
    reps={normal(native(h)) for h in H}
    require(len(reps)==4 and solved in reps,'pure cosets')
    lifts=[solved,*sorted(reps-{solved})]
    lifts+= [translate(x,t) for x in lifts]
    for rows,full in [(lifts[:4],H),(lifts[4:],L)]:
        require({perm(step(c,x)) for c in pure for x in rows}==full,'incomplete lifts')
        for u in full:validate(native(u))
    return lifts,active,(census(k,H),census(k,L))

def write(tmp,cs,target=CASES[33]):
    lifts,active,counts=parameters(target)
    ids={x:i for i,x in enumerate(cs)}
    require(len(cs)==len(ids)==11520 and set(ids)==set(corner_tree()),'corner table')
    require(array('H').itemsize==2 and array('I').itemsize==4,'native model layout')
    with (tmp/'model').open('ab') as f:
        f.write(b''.join(lifts))
        for h in lifts:
            p=pose(h[:24])
            row=array('H',(ids[b''.join(p[x[i:i+4]] for i in range(0,24,4))] for x in cs))
            require(len(set(row))==11520,'corner permutation')
            row.tofile(f)
        f.write(active)
        array('I',counts).tofile(f)
    return lifts

def reference(tmp,base):
    # Direct actions of H and K0, independent of the packed factorization.
    from operator import itemgetter
    L,k,H,_,_=half(perm(CASES[base]))
    transforms=[(itemgetter(*p),c+bytes(196)) for p,c in K if kmap(p,c) in k]
    relabel=[(pose(t[:24]),bytes(dict(zip(solved[24:],t[24:])).get(i,0) for i in range(60))+bytes(196))
             for h in H for t in [native(h)]]
    def order(x):return x[24:36],x
    def project(x):
        best=None
        for permute,c in transforms:
            z=bytes(permute(x)).translate(c)
            for poses,mapping in relabel:
                if mapping[z[24]]!=24:continue
                y=b''.join(poses[z[j:j+4]] for j in range(0,24,4))+z[24:].translate(mapping)
                if best is None or order(y)<order(best):best=y
        return best
    raw={solved}
    seen=set()
    prior=[set(),set()]
    for d in range(4):
        expected={project(y) for y in raw}-seen
        data=(tmp/str(d)).read_bytes()
        actual={data[j:j+60] for j in range(0,len(data),60)}
        require(expected==actual and len(data)==len(actual)*60,'ordinary full rows')
        for i,t in enumerate((CASES[base],CASES[PAIRS[base]])):
            translated={project(translate(t,x)) for x in raw}-prior[i]
            prior[i].update(translated)
            require(len(translated)==len(actual),'translation not bijective')
            data=(tmp/f'{d}-{i}').read_bytes()
            require(translated=={data[j:j+60] for j in range(0,len(data),60)}
                    and len(data)==len(translated)*60,'translated full rows')
        print('directly checked depth',d,'raw',len(raw),'quotient',len(actual))
        seen.update(expected)
        if d<3:raw={step(x,m) for x in raw for m in moves}

def main():
    from twist_packed import model
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--queue',action='store_true',help='rebuild and compare the full queue')
    parser.add_argument('bases',type=int,nargs='*')
    args=parser.parse_args()
    if args.queue:
        from order_six import targets
        q=targets()
        require(all(q[i]==t for i,t in CASES.items()),'queue binding')
    with TemporaryDirectory() as name:
        tmp=Path(name)
        exe=tmp/'check'
        subprocess.run(['c++','-std=c++17','-O3',Path(__file__).with_suffix('.cpp'),'-o',exe],check=True)
        _,cs=model(tmp)
        prefix=(tmp/'model').read_bytes()
        for i in args.bases or PAIRS:
            t,u=CASES[i],CASES[PAIRS[i]]
            print('pair',i,PAIRS[i],flush=True)
            (tmp/'model').write_bytes(prefix)
            lifts=write(tmp,cs,t)
            other,active,counts=parameters(u)
            require(other[:4]==lifts[:4] and other[4:]==[step(x,D) for x in lifts[4:]],'flip lifts')
            require((active,counts)==parameters(t)[1:],'different flip graph')
            subprocess.run([exe],cwd=tmp,check=True)
            reference(tmp,i)

if __name__=='__main__':main()
