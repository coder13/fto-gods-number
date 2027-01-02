"""Replay the two frozen asymmetric partition samples without running the sampler."""
import gzip,json
from collections import Counter
from hashlib import sha256
from pathlib import Path
from model import group_actions,play,require,solved,step
from order_six import audit,fmt
from run import parse
from six_generic import orientations,decode,partition
from six_mixed_witnesses import unpack

ROOT=Path(__file__).resolve().parent/'results/six-generic'
COUNTS=(24403,25034)
DIGEST='a6074888f310399103952d8ef9eed0b6668cb83f5f24943b4db74639a6aabb48'

def manifest():
    spec=json.loads((ROOT/'manifest.json').read_text())
    bases=[bytes.fromhex(x) for x in spec['bases']]
    require(len(bases)==2 and bases[0][24:36]==bases[1][24:36],'shared edge')
    require(partition(bases[0][36:])!=partition(bases[1][36:]),'same center partition')
    orient=tuple(spec['orient'])
    require(all(orientations(b)==orient for b in bases),'orientation mismatch')
    return bases,orient

def samples():
    data=gzip.decompress((ROOT/'words.tsv.gz').read_bytes())
    require(sha256(data).hexdigest()==DIGEST,'changed generic rows')
    states=[];lines=[]
    for i,line in enumerate(data.decode().splitlines()):
        raw,w=line.split('\t')
        x=bytes.fromhex(raw)
        require(len(x)==60 and len(parse(w))==23,'generic widths')
        states.append(x)
        lines.append(f'{i}\t{line}')
    require(len(set(states))==len(states)==sum(COUNTS),'generic count')
    words=audit(states,lines)
    return {states[i]:w for i,w in words.items()}

def verify():
    words=samples()
    bases,orient=manifest()
    G=group_actions()
    count=Counter()
    bodies=[set(),set()]
    raw=gzip.decompress((ROOT/'matches.tsv.gz').read_bytes()).decode().splitlines()
    require(len(raw)==len(words),'meeting count')
    for line,(x,w) in zip(raw,words.items(),strict=True):
        i,meet=line.split('\t',1)
        i=int(i)
        require(i in (0,1) and decode(orient,meet)==(x,w),'meeting decode')
        b=bases[i]
        require(b[24:36]==x[24:36] and partition(b[36:])==partition(x[36:]),'partition')
        v,g,l,r=map(int,meet.split())
        a,c=G[orient[v]]
        p,d=G[g]
        y=step(c,step(x,a))
        start,u=unpack(l,11)
        goal,z=unpack(r,12)
        mid=play(step(y,start),u)
        require(step(d,step(mid,p))==play(step(solved,goal),z),'raw middle')
        bodies[i].add(x[24:])
        count[i]+=1
    require(tuple(count[i] for i in range(2))==COUNTS,'partition counts')
    require(len(bodies[0]|bodies[1])==1152 and all(len(b)==576 for b in bodies),'assignment coverage')
    return words

if __name__=='__main__':
    print('verified generic words',len(verify()))
