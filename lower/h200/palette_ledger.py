"""First verified solution wins. Unset bits only mean 'still open'.

One ledger fixes the native edge permutation and the two unnamed centre
partitions. The 576 choices of colour names are *different* bodies. A
solution for one never sets a bit for another. Rows are local to this
batch. Test disjointness before adding to any global census.
"""
from functools import cache
import gzip
from itertools import permutations
from pathlib import Path
import struct

from audit_rows import corners, native_end, physical_maps, physical_play
from model import frames, parity, require, solved, step, undo
from positive import convert, stickers32
from run import fmt

N=11520
BODIES=576
PALETTES=((36,37,38,41),(39,40,42,43))
SITES=tuple(tuple(i for i,z in enumerate(solved[36:]) if z in pal) for pal in PALETTES)
NAMES=tuple(tuple(permutations(p)) for p in PALETTES)
INDEX=tuple({t:i for i,t in enumerate(p)} for p in NAMES)
MAGIC=b'FTO-PAL1'
HEADER=struct.Struct('<8s36sI')
# 3-byte slot, 1-byte length and 23 nibbles padded to twelve bytes.
RECORD=struct.Struct('<I12s')


@cache
def tables():
    cs=sorted(corners())
    goals={convert.project(y):y for p in stickers32.frames()
           if (y:=step(stickers32.SOLVED,p))}
    require(len(cs)==N and set(goals)==set(frames),'puzzle model')
    return cs,{x:i for i,x in enumerate(cs)},goals,physical_maps()


class PaletteLedger:
    def __init__(self,body):
        body=bytes(body)
        self.edge=body[:12]
        require(len(body)==36 and sorted(self.edge)==list(range(24,36))
                and not parity(self.edge),'edge permutation')
        self.groups=[]
        for sites,names in zip(SITES,PALETTES):
            g=sorted(tuple(i for i in sites if body[12+i]==z) for z in names)
            require(all(len(b)==3 for b in g),'palette multiplicities')
            self.groups.append(g)
        self.cs,self.corner,self.goals,self.geo=tables()
        self.mask=bytearray(BODIES*N//8)
        self.counts=[0]*BODIES
        self.total=0
        self.records=bytearray()

    def body(self,k):
        require(0<=k<BODIES,'palette ID')
        center=bytearray(24)
        for g,names,j in zip(self.groups,NAMES,divmod(k,24)):
            for block,color in zip(g,names[j]):
                for i in block:center[i]=color
        return self.edge+bytes(center)

    def slot(self,state):
        require(len(state)==60 and state[24:36]==self.edge and state[:24] in self.corner,
                'wrong edges or corners')
        k=0
        for g,ix in zip(self.groups,INDEX):
            tag=tuple(state[36+b[0]] for b in g)
            require(tag in ix and all(state[36+i]==z for z,b in zip(tag,g) for i in b[1:]),
                    'wrong partition')
            k=24*k+ix[tag]
        return k*N+self.corner[state[:24]]

    def state(self,i):
        require(0<=i<N*BODIES,'slot outside batch')
        k,j=divmod(i,N)
        return self.cs[j]+self.body(k)

    def covered(self,i):
        require(0<=i<N*BODIES,'invalid slot')
        return bool(self.mask[i>>3] & (1<<(i&7)))

    def outstanding(self,k):
        require(0<=k<BODIES,'palette ID')
        if self.counts[k]<N:
            for i in range(k*N,k*N+N):
                if not self.covered(i):yield i

    def offer(self,state,word):
        """Skip duplicates before replay. Commit a fresh bit only after both checks."""
        state=bytes(state)
        i=self.slot(state)
        if self.covered(i):return False
        w=list(word)
        require(len(w)<=23 and all(type(m)==int and 0<=m<16 for m in w),'move budget or ID')
        end=native_end(state,w)
        require(end in self.goals,'invalid native witness')
        raw=physical_play(self.goals[end],undo(w),self.geo)
        require(convert.project(raw)==state and physical_play(raw,w,self.geo)==self.goals[end],
                'invalid sticker witness')
        packed=sum(m<<(4*j) for j,m in enumerate(w))
        self.records.extend(RECORD.pack(i|(len(w)<<24),packed.to_bytes(12,'little')))
        self.mask[i>>3]|=1<<(i&7)
        self.counts[i//N]+=1
        self.total+=1
        return True

    def save(self,path):
        with Path(path).open('xb') as f:
            f.write(HEADER.pack(MAGIC,self.body(0),self.total))
            f.write(self.records)

    @staticmethod
    def unpack(a,b):
        i=a&0xffffff
        n=a>>24
        raw=int.from_bytes(b,'little')
        require(n<=23 and not (raw>>(4*n)),'invalid length or padding')
        return i,[(raw>>(4*j))&15 for j in range(n)]

    @classmethod
    def load(cls,path,expected_body):
        """Reconstruct the bitset by replay. Never trust a saved success flag."""
        batch=cls(expected_body)
        with Path(path).open('rb') as f:
            magic,base,n=HEADER.unpack(f.read(HEADER.size))
            require(magic==MAGIC and base==batch.body(0) and n<=BODIES*N,'wrong ledger')
            for _ in range(n):
                i,w=cls.unpack(*RECORD.unpack(f.read(RECORD.size)))
                require(batch.offer(batch.state(i),w),'duplicate record')
            require(not f.read(1),'trailing record')
        return batch

    def export(self,k):
        """Hand a finished body to the usual FTO1 and Lean family checkers."""
        require(0<=k<BODIES and self.counts[k]==N,'incomplete family')
        words=[None]*N
        for a,b in RECORD.iter_unpack(self.records):
            if (a&0xffffff)//N==k:
                i,w=self.unpack(a,b)
                words[i%N]=fmt(w)
        require(None not in words,'missing solution')
        raw='FTO1 '+self.body(k).hex()+'\n'+'\n'.join(words)+'\n'
        return gzip.compress(raw.encode(),mtime=0)
