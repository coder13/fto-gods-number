"""Test two asymmetric partitions, 576 center assignments each."""
from pathlib import Path
from tempfile import TemporaryDirectory
from array import array
from functools import cache
from operator import itemgetter
import argparse,random,subprocess,time
from model import group_actions,allow,solved,play,undo,rotations,identity,require,step,frames,moves
from inverse_six_test import conjugate
from six_mixed import action,inv
from six_mixed_witnesses import unpack
from twist_packed import model
from order_six import audit,fmt

HERE=Path(__file__).resolve().parent
G=group_actions()

def orientations(t):
    normalized={}
    for i,(p,c) in enumerate(G):
        edge=step(c,step(t,p[24:36]))
        if edge[0]==24:
            require(edge not in normalized,'edge stabilizer must be trivial')
            normalized[edge]=i
    require(len(normalized)==48,'expected 48 normalized orientations')
    return tuple(normalized[e] for e in sorted(normalized))

@cache
def reverse_action(i):
    p,c=G[i]
    return itemgetter(*inv(p)),inv(c)+bytes(range(60,256)),conjugate(inv(p))

FAST=tuple(itemgetter(*p) for p in moves)
@cache
def undo_frame(r):
    return itemgetter(*inv(r)),conjugate(inv(r))

def decode(orient,line):
    """Invert both center and position transports, recovering the initial state and solution."""
    v,g,left,right=map(int,line.split())
    require(0<=v<len(orient) and 0<=g<len(G),'bad orientation')
    r,w=unpack(left,11)
    s,z=unpack(right,12)
    pg,cg,mg=reverse_action(g)
    pv,cv,mv=reverse_action(orient[v])
    pr,mr=undo_frame(r)
    state=step(solved,s)
    for m in z:state=FAST[m](state)
    state=bytes(pg(state)).translate(cg)
    for m in undo(w):state=FAST[m](state)
    state=bytes(pv(pr(state))).translate(cv)
    word=[mv[mr[m]] for m in w]+[mv[mr[mg[m]]] for m in undo(z)]
    return state,word

def examples():
    r=random.Random(7136)
    word=[r.randrange(16)]
    while len(word)<25:
        word.append(r.choice([i for i in range(16) if allow[16*word[-1]+i]]))
    a=play(solved,word)
    b=bytearray(a)
    for sites in ([36,37,38],[45,46,47]):
        i,j,k=sites
        b[i],b[j],b[k]=a[j],a[k],a[i]
    return a,bytes(b)

def partition(s):
    d={}
    return bytes(d.setdefault(a,len(d)) for a in s)

def write_model(tmp,bases):
    require(len(bases)==2 and bases[0][24:36]==bases[1][24:36],'same-edge pair')
    require(partition(bases[0][36:])!=partition(bases[1][36:]),'same partition')
    orient=orientations(bases[0])
    model(tmp)
    with (tmp/'model').open('ab') as f:
        f.write(b''.join(rotations))
        f.write(b''.join(action(p,c) for p,c in G))
        f.write(b''.join(bases))
        array('H',orient).tofile(f)
    return orient

def replay(base,orient,path):
    q=[];records=[];assigned=set()
    for line in path.read_text().splitlines():
        x,w=decode(orient,line)
        require(x[24:36]==base[24:36] and partition(x[36:])==partition(base[36:]),'unexpected partition')
        records.append(f'{len(q)}\t{x.hex()}\t{fmt(w)}')
        assigned.add(x[36:])
        q.append(x)
    require(len(set(q))==len(q)>0,'duplicate hit or empty stream')
    require(len(audit(q,records))==len(q),'failed replay')
    print('verified',len(q),'assignments',len(assigned),'base',sum(x[24:]==base[24:] for x in q),flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--take',type=int,choices=range(1,5),default=1)
    parser.add_argument('--save',type=Path)
    args=parser.parse_args()
    if args.save:require(not args.save.exists(),'choose a fresh directory')
    bases=examples()
    with TemporaryDirectory(dir=HERE,prefix='six_generic_') as name:
        tmp=Path(name)
        exe=tmp/'test'
        subprocess.run(['c++','-O3','-march=native','-pthread','-std=c++17',HERE/'six_generic.cpp','-o',exe],check=True)
        orient=write_model(tmp,bases)
        log=subprocess.check_output([exe,str(args.take)],cwd=tmp)
        print(log.decode(),end='',flush=True)
        start=time.monotonic()
        for i,b in enumerate(bases):replay(b,orient,tmp/f'hits{i}')
        print('replay seconds',time.monotonic()-start)
        if args.save:
            import gzip,json
            args.save.mkdir()
            (args.save/'manifest.json').write_text(json.dumps(dict(bases=[x.hex() for x in bases],orient=orient,take=args.take))+'\n')
            (args.save/'run.log').write_bytes(log)
            raw=[];words=[]
            for i,b in enumerate(bases):
                for line in (tmp/f'hits{i}').read_text().splitlines():
                    x,w=decode(orient,line)
                    raw.append(f'{i}\t'+line.replace(' ','\t')+'\n')
                    words.append(f'{x.hex()}\t{fmt(w)}\n')
            for name,rows in [('matches',raw),('words',words)]:
                (args.save/(name+'.tsv.gz')).write_bytes(gzip.compress(''.join(rows).encode(),compresslevel=6,mtime=0))
if __name__=='__main__':main()
