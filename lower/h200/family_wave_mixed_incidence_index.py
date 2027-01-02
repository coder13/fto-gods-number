"""Build and query a compact exact A/B block-incidence index."""
import argparse
from array import array
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from struct import Struct
from time import perf_counter
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from family_wave_mixed_incidence_verify import AS, BS, components, fixed, inv, mul
from global_checker_route import A, B
from model import rotations, solved, require

RECORD=Struct('<HB B H B')
SITES=(AS,BS)


def build(path):
    ac,at=components(A);bc,bt=components(B)
    corners={p[:24]:i for i,p in enumerate(bc)}
    edges={p[24:36]:i for i,p in enumerate(bt)}
    actions={}
    for ci,c in enumerate(ac):
        for ti,t in enumerate(at):
            a=mul(c,t)
            for ri,r in enumerate(rotations):
                ar=mul(a,r)
                cj=corners.get(ar[:24]);tj=edges.get(ar[24:36])
                if cj is None or tj is None:continue
                b=mul(bc[cj],bt[tj])
                h=mul(ar,inv(b))
                require(h[:36]==bytes(range(36)) and h not in actions,'relative')
                actions[h]=(ci,ti,ri,cj,tj)
    require(len(actions)==11520,'relative count')
    palettes=sorted(fixed(tuple(range(12))))
    require(len(palettes)==369600,'palette count')
    ranks={c:i for i,c in enumerate(palettes)}
    masks=[[0]*len(palettes) for _ in SITES];records=[]
    for h,record in sorted(actions.items()):
        colors=[fixed(tuple(sites.index(h[i]) for i in sites)) for sites in SITES]
        if not all(colors):continue
        flag=1<<len(records);records.append(record)
        for m,rows in zip(masks,colors):
            for c in rows:m[ranks[c]]|=flag
    require(len(records)==1491 and all(all(m) for m in masks),'viable actions')
    width=(len(records)+7)//8
    metadata=dict(version=1,actions=len(records),palette_size=len(palettes),width=width)
    files={'manifest.json':json.dumps(metadata,sort_keys=True).encode(),
           'actions.bin':b''.join(RECORD.pack(*r) for r in records)}
    for name,m in zip(('A','B'),masks):
        signatures=sorted(set(m));lookup={v:i for i,v in enumerate(signatures)}
        require(len(signatures)<65536,'signature count')
        files[name+'.bits']=b''.join(x.to_bytes(width,'little') for x in signatures)
        ids=array('H',(lookup[x] for x in m))
        import sys
        if sys.byteorder!='little':ids.byteswap()
        files[name+'.ids']=ids.tobytes()
    with ZipFile(path,'w',ZIP_DEFLATED,compresslevel=9) as z:
        for name,raw in files.items():
            info=ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.compress_type=ZIP_DEFLATED
            z.writestr(info,raw,compresslevel=9)
    return metadata


class Index:
    def __init__(self,path):
        with ZipFile(path) as z:
            m=json.loads(z.read('manifest.json'));require(m['version']==1,'version')
            self.actions=list(RECORD.iter_unpack(z.read('actions.bin')))
            require(len(self.actions)==m['actions'],'action count')
            width=m['width'];self.signatures=[];self.ids=[]
            for name in ('A','B'):
                raw=z.read(name+'.bits')
                require(len(raw)%width==0,'signature width')
                self.signatures.append([int.from_bytes(raw[i:i+width],'little')
                                        for i in range(0,len(raw),width)])
                ids=array('H');ids.frombytes(z.read(name+'.ids'))
                import sys
                if sys.byteorder!='little':ids.byteswap()
                require(len(ids)==m['palette_size'] and max(ids)<len(self.signatures[-1]),'ids')
                self.ids.append(ids)
        self.labels=[sorted({solved[i] for i in sites}) for sites in SITES]

    def rank(self,x,side):
        counts=[3]*4;ways=369600;r=0
        for j,i in enumerate(SITES[side]):
            c=self.labels[side].index(x[i]);remaining=12-j
            require(counts[c]>0,'unbalanced palette')
            r+=ways*sum(counts[:c])//remaining
            ways=ways*counts[c]//remaining;counts[c]-=1
        require(ways==1 and 0<=r<369600,'rank')
        return r

    def matches(self,x):
        require(len(x)==60,'state width')
        masks=[self.signatures[s][self.ids[s][self.rank(x,s)]] for s in range(2)]
        both=masks[0]&masks[1];out=[]
        while both:
            bit=both&-both;i=bit.bit_length()-1
            out.append(self.actions[i]);both-=bit
        return out


def check(index,states):
    ac,at=components(A);bc,bt=components(B)
    counts=Counter()
    for x in states:
        matches=index.matches(x);counts[len(matches)]+=1
        for ci,ti,ri,cj,tj in matches:
            a=mul(ac[ci],at[ti]);b=mul(bc[cj],bt[tj])
            require(mul(x,b)==mul(mul(x,a),rotations[ri]),'physical match')
    return dict(sorted(counts.items()))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('index',type=Path)
    p.add_argument('--build',action='store_true')
    p.add_argument('--states',type=Path,help='concatenated 60-byte native states')
    a=p.parse_args();t=perf_counter()
    if a.build:print('built',build(a.index))
    idx=Index(a.index)
    if a.states:
        data=a.states.read_bytes();require(len(data)%60==0,'state file')
        print('checked',check(idx,[data[i:i+60] for i in range(0,len(data),60)]))
    print('sha256',sha256(a.index.read_bytes()).hexdigest(),'seconds',round(perf_counter()-t,3))
