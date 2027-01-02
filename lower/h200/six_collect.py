"""Recover all corner starts found at edge and centre intersections for one body.

Sampling is positive only. A missing row here never certifies a distance.
"""
from array import array
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import subprocess
from model import group_actions,require,step
from inverse_six_test import conjugate,inverted
from order_six import ROOT,audit,fmt
from six_sample import lifted,model,replay,write

def example():
    return bytes.fromhex((ROOT/'six-samples/eight33-c/words.tsv').read_text().split()[1])

def orbits(t,cs):
    ix={v:i for i,v in enumerate(cs)}
    stabilizer=[(p,c) for p,c in group_actions() if step(c,step(t,p[24:]))==t[24:]]
    require(len(stabilizer)==6,'expected body stabilizer six')
    reps=[]
    for x in cs:
        reps.append(min((ix[step(c,step(x,p[:24]))],p) for p,c in stabilizer))
    return reps

def reversals(t,q,reps):
    y=inverted(t)
    h=[(p,c) for p,c in group_actions() if step(c,step(y,p[24:]))==t[24:]]
    if not h:return {}
    p,c=h[0]
    lookup={s:i for i,s in enumerate(q)}
    links={}
    for i in {r for r,_ in reps}:
        j=lookup[step(c,step(inverted(q[i]),p))]
        r,g=reps[j]
        links[i]=(r,step(p,g))
    require(all(links[j][0]==i for i,(j,_) in links.items()),'nonreciprocal inverse')
    return links

def arrange(tmp,t,cs,variants,reps,fold=False):
    # Keep actual hit coordinates. Only the duplicate-suppression key
    # changes. The inverse destination still requires a replay in six_close.
    claims=[r for r,_ in reps]
    if fold:
        links=reversals(t,[c+t[24:] for c in cs],reps)
        require(bool(links),'no inverse action on this body')
        claims=[min(r,links[r][0]) for r in claims]
        print('inverse classes',len(set(claims)),flush=True)
    ix={v:i for i,v in enumerate(cs)}
    inverse=[]
    with (tmp/'collect').open('wb') as f:
        for p,batch in variants:
            c=next(c for a,c in group_actions() if a==p and step(c,step(t,p))==batch[0])
            ids=[None]*len(cs)
            for i,x in enumerate(cs):ids[ix[step(c,step(x,p[:24]))]]=i
            require(set(ids)==set(range(len(cs))),'corner lift')
            array('H',(claims[i] for i in ids)).tofile(f)
            inverse.append(ids)
    return inverse

def reconstruct(tmp,path,t,cs,edges,variants,reps,inverse):
    q=[v+t[24:] for v in cs]
    lines=path.read_text().splitlines()
    require(len(lines)%3==0,'truncated match')
    batches=[(p,{}) for p,_ in variants]
    for j in range(0,len(lines),3):
        ct,k=map(int,lines[j].split())
        require(0<=ct<len(cs) and 0<=k<8,'bad lift')
        i=inverse[k][ct]
        batches[k][1][i]=cs[ct]+variants[k][1][0][24:]
        lines[j]=f'{i} {k}'
    raw=tmp/'raw'
    raw.write_text('\n'.join(lines))
    words=replay(raw,9,q,range(len(q)),edges,cs,batches)
    records={}
    for i,w in audit(q,words.splitlines()).items():
        r,p=reps[i]
        require(r not in records,'repeated representative')
        rename=conjugate(p)
        records[r]=f'{r}\t{q[r].hex()}\t{fmt([rename[m] for m in w])}\n'
    audit(q,records.values())
    return ''.join(records[r] for r in sorted(records))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--state',type=bytes.fromhex,default=example())
    parser.add_argument('--threads',type=int,choices=range(1,7),default=4)
    parser.add_argument('--buckets',type=int,default=512)
    parser.add_argument('--start',type=int,default=0)
    parser.add_argument('--replay',action='store_true')
    parser.add_argument('--fold-inverses',action='store_true',help='claim one path per inverse pair for six_close.py')
    args=parser.parse_args()
    require(0<args.buckets<=416888 and 0<=args.start<416888,'bucket range')
    dest=args.dest.resolve()
    if not args.replay:dest.mkdir()
    t=args.state
    variants=lifted({0:t})
    with TemporaryDirectory() as name:
        tmp=Path(name)
        edges,cs=model(tmp)
        reps=orbits(t,cs)
        counts=Counter(i for i,_ in reps)
        print('corner orbits',len(counts),'by size',Counter(counts.values()),flush=True)
        inverse=arrange(tmp,t,cs,variants,reps,args.fold_inverses)
        if not args.replay:
            write(tmp,{0:t},cs)
            for _,batch in variants:write(tmp,batch,cs,True)
            exe=tmp/'sample'
            subprocess.run(['c++','-std=c++17','-O3','-march=native','-pthread','-DWHOLE_BODY',
                            Path(__file__).with_name('six_sample.cpp'),'-o',exe],check=True)
            (tmp/'matches').symlink_to(dest/'matches')
            subprocess.run([exe,'9',str(args.threads),str(args.buckets),str(args.start),'0'],cwd=tmp,check=True)
        result=reconstruct(tmp,dest/'matches',t,cs,edges,variants,reps,inverse)
        if args.replay:require(result==(dest/'words.tsv').read_text(),'changed word bank')
        else:
            with (dest/'words.tsv').open('x') as f:f.write(result)
        got={int(line.split()[0]) for line in result.splitlines()}
        print('covered',sum(counts[i] for i in got),'of',len(cs),'missing classes',len(counts)-len(got))

if __name__=='__main__':main()
