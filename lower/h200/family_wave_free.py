"""Factor and check 10+13 positive matches with one completely free palette."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import struct
import subprocess
from time import perf_counter

from family_wave_many import HERE,build,encode,panels,solved
from family_wave_join import projection
from family_wave_colour import variants,BUCKETS,ALPHABETS,digest
from model import require
from neighbor_seeds import transform_body

SAVED=HERE/'results/family-wave/free'
PALETTE=[j-24 for j in range(36,60) if solved[j] in ALPHABETS[1]]
N=369600
C=11520


def panel():
    base=panels()['far'][0]
    require(sum(transform_body(base,g)[:12]==base[:12] for g in range(576))==1,
            'nontrivial edge stabilizer')
    rng=Random(781937)
    items=[base]
    used=set()
    while len(items)<17:
        b=bytearray(base)
        labels=[b[k] for k in PALETTE]
        rng.shuffle(labels)
        for k,x in zip(PALETTE,labels):b[k]=x
        b=bytes(b)
        if b in used:continue
        used.update(variants(b))
        items.append(b)
    require(len({x for item in items for x in variants(item)})==len(items)*576,
            'overlapping controls')
    return items


def rank(b):
    # Independent lexicographic rank using remaining multiplicities.
    ways=N
    r=0
    counts=[3]*4
    for i,j in enumerate(PALETTE):
        x=ALPHABETS[1].index(b[j])
        r+=ways*sum(counts[:x])//(12-i)
        ways=ways*counts[x]//(12-i)
        counts[x]-=1
    require(ways==1 and 0<=r<N,'palette rank')
    return r


def sample_rows(items):
    return [rank(b) for x in items for b in variants(x)[:24]]

def compare(d,tag):
    items=panel()
    ranks=sample_rows(items)
    require((d/'control').read_bytes()==encode(items),'wrong panel')
    expected=bytearray(24*len(ranks)*2*1440)
    totals=[]
    for i,g in enumerate(BUCKETS):
        total=0
        with (d/f'ref{g}').open('rb') as f:
            for j in range(len(items)):
                n,=struct.unpack('<I',f.read(4))
                total+=n
                for _,_,key,_,_ in struct.iter_unpack('<QQIHH',f.read(n*24)):
                    name,k=divmod(key,C)
                    a,b=divmod(name,24)
                    ix=((a*len(ranks)+24*j+b)*2+i)*1440+(k>>3)
                    require(not expected[ix]&(1<<(k&7)),'duplicate')
                    expected[ix]|=1<<(k&7)
            require(not f.read(1),'extra receipt')
        totals.append(total)
    actual=(d/(tag+'.check')).read_bytes()
    require(actual==expected,'starting corner differences')
    counts=(d/(tag+'.counts')).read_bytes()
    require(len(counts)==24*N*6,'length')
    for j,row in enumerate((d/'ref.counts').read_text().splitlines()):
        item,ab=divmod(j,576)
        a,b=divmod(ab,24)
        pos=a*N+ranks[item*24+b]
        require(tuple(map(int,row.split()))==struct.unpack_from('<HHH',counts,6*pos),'incorrect union')
    require(j+1==576*len(items),'short control')
    return dict(starts=totals,families=j+1,sha256=sha256(actual).hexdigest())


def coverage(counts):
    hist=[Counter(),Counter(),Counter()]
    for x,y,z in struct.iter_unpack('<HHH',counts):
        if not (max(x,y)<=z<=min(C,x+y)):raise ValueError('invalid union')
        hist[0][x]+=1
        hist[1][y]+=1
        hist[2][z]+=1
    return [{str(k):h[k] for k in sorted(h)} for h in hist]


def summary(hist):
    out=[]
    for h in hist:
        total=sum(h.values())
        require(total==N*24,'family count')
        cumulative=0
        middle=[]
        for k,n in sorted((int(k),n) for k,n in h.items()):
            for i in [total//2-1,total//2]:
                if cumulative<=i<cumulative+n:middle.append(C-k)
            cumulative+=n
        out.append(dict(hits=sum(int(k)*v for k,v in h.items()),closed=h.get(str(C),0),
                        untouched=h.get('0',0),minimum_missing=C-max(map(int,h)),
                        median_missing=sum(middle)/2,maximum_missing=C-min(map(int,h))))
    return out


def verify(d):
    control=compare(d,'fast')
    for suffix in ['.check','.counts']:
        require(digest(d/('fast'+suffix))==digest(d/('scalar'+suffix)),'scalar disagreement')
    info=coverage((d/'fast.counts').read_bytes())
    totals=summary(info)
    counts=[r['hits'] for r in totals]
    for tag in ['fast','scalar']:
        last=(d/(tag+'.log')).read_text().splitlines()[-1].split()
        i=last.index('hits')
        require(list(map(int,last[i+1:i+4]))==counts,'output disagreement')
    results=dict(panel=digest(d/'control'),control=control,counts=digest(d/'fast.counts'),
                 factors={f'g{g}.{suffix}':digest(d/f'g{g}.{suffix}')
                          for g in BUCKETS for suffix in ['left','right']},
                 summary=totals,overlap=counts[0]+counts[1]-counts[2],
                 added=counts[2]-counts[0],missing=24*N*C-counts[2])
    return info,results


def timing(d):
    return {k:(d/(k+'.log')).read_text().splitlines()
            for k in ['paths','fast','scalar','ref248862','ref99549','replay']}


def run(d):
    build(d)
    (d/'physical').write_bytes(projection())
    (d/'control').write_bytes(encode(panel()))
    for name,src,flags in [('paths','free_paths',[]),('scan','free',[]),
                           ('scalar','free',['-DFREE_SCALAR']),('colour','colour',[]),
                           ('check','colour_audit',[])]:
        subprocess.run(['c++','-O3','-std=c++17','-march=native','-pthread',*flags,
                        HERE/f'family_wave_{src}.cpp','-o',d/name],check=True)

    def stage(log,binary,*args):
        t=perf_counter()
        with (d/(log+'.log')).open('x') as stream:
            subprocess.run([d/binary,'model',*map(str,args)],cwd=d,check=True,
                           stdout=stream if log=='replay' else subprocess.DEVNULL,
                           stderr=None if log=='replay' else stream)
        print(log,round(perf_counter()-t,3),flush=True)

    stage('paths','paths','control','g',*BUCKETS)
    stems=[f'g{k}' for k in BUCKETS]
    stage('fast','scan','physical','control','fast',24,3,*stems)
    stage('scalar','scalar','physical','control','scalar',24,3,*stems)
    for g in BUCKETS:
        stage(f'ref{g}','colour','control',len(panel()),g,f'ref{g}',4)
    stage('replay','check','physical','control',*(f'ref{g}' for g in BUCKETS),'ref')
    hist,result=verify(d)
    (d/'timing.json').write_text(json.dumps(timing(d),indent=2)+'\n')
    require(hist==json.loads((SAVED/'coverage.json').read_text()),'coverage')
    require(result==json.loads((SAVED/'result.json').read_text()),'result digests')


def examples(raw):
    # First-appearance canonical names, by a separate recursion over labels.
    from family_wave_many import recover,reverse_of
    from family_wave_names import kernel
    import tempfile
    x=bytearray(panel()[0])
    items=[]
    counts=[0]*4

    def extend(j,used):
        if j==12:
            items.append(bytes(x))
            return
        for c in range(min(used+1,4)):
            if counts[c]==3:continue
            x[PALETTE[j]]=ALPHABETS[1][c]
            counts[c]+=1
            extend(j+1,max(used,c+1))
            counts[c]-=1

    extend(0,0)
    require(len(items)==15400,'partition count')
    rows=recover(items,raw,10,13)
    require(len(rows)==15400 and {x[24:] for x in rows}==set(items),'partition witnesses')
    reverse=reverse_of([rows])
    print('Explicit starts',len(rows),'reverse',len(reverse),flush=True)
    with tempfile.TemporaryDirectory() as d:
        lean=kernel(Path(d),rows,reverse)
    return dict(sha256=sha256(raw).hexdigest(),lean=lean,forward=len(rows),reverse=len(reverse))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,help='new directory for the native search and independent controls')
    parser.add_argument('--examples',action='store_true',help='also replay the 15,400 samples in Lean')
    args=parser.parse_args()
    if args.run:
        run(args.run.resolve())
    if args.examples:
        raw=gzip.decompress((SAVED/'examples.gz').read_bytes())
        if args.run:
            d=args.run.resolve()
            subprocess.run(['c++','-O3','-std=c++17','-march=native',
                            HERE/'family_wave_free_sample.cpp','-o',d/'sample'],check=True)
            regenerated=subprocess.check_output([d/'sample','model','physical','control','g248862'],cwd=d)
            require(raw==regenerated,'sample receipts')
        require(examples(raw)==json.loads((SAVED/'examples.json').read_text()),'example certificate')
    info=json.loads((SAVED/'result.json').read_text())
    require(sha256(encode(panel())).hexdigest()==info['panel'],'inputs')
    hist=json.loads((SAVED/'coverage.json').read_text())
    totals=summary(hist)
    require(info['summary']==totals,'counts')
    x,y,z=[t['hits'] for t in totals]
    require((x+y-z,z-x,24*N*C-z)==(info['overlap'],info['added'],info['missing']),'arithmetic')
    print('Summary checked.',totals)


if __name__=='__main__':
    main()
