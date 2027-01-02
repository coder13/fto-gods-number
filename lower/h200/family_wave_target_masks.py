"""Compare dense and adaptive target-mask storage on the frozen CPU fixture."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from sys import getsizeof
from time import perf_counter
from family_wave_target_stream import batches, WIDTH
from model import require


class Store:
    def __init__(self,adaptive):
        self.adaptive=adaptive
        self.data={}
    def add(self,body,c,proof):
        require(len(body)==36 and 0<=c<11520,'coordinate')
        row=self.data.get(body)
        if row is None:
            row={} if self.adaptive else (bytearray(WIDTH),bytearray(WIDTH))
            self.data[body]=row
        if isinstance(row,dict):
            row[c]=row.get(c,False) or proof
            if len(row)<=256:return
            dense=(bytearray(WIDTH),bytearray(WIDTH))
            for i,p in row.items():self.mark(dense,i,p)
            self.data[body]=dense
        else:self.mark(row,c,proof)
    @staticmethod
    def mark(row,c,proof):
        i,b=divmod(c,8);row[0][i]|=1<<b
        if proof:row[1][i]|=1<<b
    def dense(self,row):
        if not isinstance(row,dict):return row
        result=(bytearray(WIDTH),bytearray(WIDTH))
        for c,p in row.items():self.mark(result,c,p)
        return result
    def digest(self):
        h=sha256()
        for body,row in sorted(self.data.items()):
            seen,proven=self.dense(row)
            h.update(body);h.update(seen);h.update(proven)
        return h.hexdigest()
    def container_bytes(self):
        # Shallow sizes of owned containers, excluding shared body and integer objects.
        total=getsizeof(self.data)
        for row in self.data.values():
            total+=getsizeof(row)
            if not isinstance(row,dict):total+=sum(getsizeof(x) for x in row)
        return total


def run(rows,adaptive):
    start=perf_counter();s=Store(adaptive)
    for body,c,p in rows:s.add(body,c,p)
    ingest=perf_counter()-start;t=perf_counter();digest=s.digest()
    return dict(ingest_s=ingest,hash_s=perf_counter()-t,digest=digest,
                container_bytes=s.container_bytes(),bodies=len(s.data),
                sparse_bodies=sum(isinstance(x,dict) for x in s.data.values()))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path)
    p.add_argument('output',type=Path);a=p.parse_args()
    # Storage-only comparison. Physical replay is performed by target_stream.
    rows=[(b,c,w!='-') for _,batch in batches(a.source) for b,c,w in batch]
    real={}
    for mode in ('dense','adaptive','adaptive','dense'):
        r=run(rows,mode=='adaptive');real.setdefault(mode,[]).append(r)
    require(len({r['digest'] for v in real.values() for r in v})==1,'real equality')
    # Artificial occupancy stress tests representation only. No proof credit.
    stress=[(i.to_bytes(36,'big'),c,c%3==0) for i in range(32) for c in range(11520)]
    dense=run(stress,False);adaptive=run(stress,True)
    require(dense['digest']==adaptive['digest'],'dense stress equality')
    result=dict(real=real,synthetic_dense_stress=dict(dense=dense,adaptive=adaptive),
                scope='Storage only. Real fixture uses supplied statuses; stress bits are synthetic. Container sizes exclude shared keys and integer objects.')
    a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
