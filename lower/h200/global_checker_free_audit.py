"""Replay a free-edge union and locate missing contiguous target intervals.

Intervals are half-open global free target indices. Body ranges permit
independent audits. A full free audit still excludes nonfree edge classes.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

from extend23 import check
from global_checker_free_index import FreeIndex, NC
from global_checker_target_schedule import EDGE_SHA256
from model import require


def audit(index, database, start_body=0, stop_body=None, limit=32):
    bodies=index.total//NC
    if stop_body is None: stop_body=bodies
    require(0<=start_body<=stop_body<=bodies and limit>=0,'audit range')
    lo,hi=start_body*NC,stop_body*NC
    width=(index.total.bit_length()+7)//8
    def key(i): return b'F'+i.to_bytes(width,'big')
    db=sqlite3.connect(database.resolve().as_uri()+'?mode=ro',uri=True)
    try:
        meta=dict(db.execute('SELECT name,value FROM metadata'))
        require(meta==dict(version='free-index-v1',edge_sha256=EDGE_SHA256,
                           free_total=str(index.total)),'union metadata')
        next_id=lo;proven=0;holes=0;intervals=0;first=[];digest=sha256()
        for k,n,w in db.execute('SELECT key,n,scramble FROM witnesses '
                                'WHERE key>=? AND key<? ORDER BY key',(key(lo),key(hi))):
            require(len(k)==width+1 and k[:1]==b'F','free key format')
            i=int.from_bytes(k[1:],'big')
            require(next_id<=i<hi,'free key ordering')
            require(0<=n==len(w)<=23 and all(c in '0123456789abcdef' for c in w),
                    'stored scramble')
            state=index.decode(i)
            require(index.encode(state,False)==i,'index round trip')
            check(state,tuple(int(c,16) for c in w))
            if next_id<i:
                holes+=i-next_id;intervals+=1
                if len(first)<limit:first.append([next_id,i])
            next_id=i+1;proven+=1
            digest.update(k+bytes([n])+w.encode('ascii'))
        if next_id<hi:
            holes+=hi-next_id;intervals+=1
            if len(first)<limit:first.append([next_id,hi])
        require(proven+holes==hi-lo,'coverage accounting')
        nonfree=0;nonfree_digest=sha256()
        for k,n,w in db.execute('SELECT key,n,scramble FROM witnesses '
                                'WHERE key>=? AND key<? ORDER BY key',(b'N',b'O')):
            require(len(k)==61 and k[:1]==b'N','nonfree key format')
            state=k[1:]
            index.validate(state)
            require(state[24:36] not in index.edge_ids and
                    index.canonical.key(state)[0]==state,'nonfree canonical key')
            require(0<=n==len(w)<=23 and all(c in '0123456789abcdef' for c in w),
                    'nonfree scramble')
            check(state,tuple(int(c,16) for c in w))
            nonfree+=1;nonfree_digest.update(k+bytes([n])+w.encode('ascii'))
        return dict(body_range=[start_body,stop_body],target_range=[lo,hi],
                    proven=proven,unknown=holes,missing_intervals=intervals,
                    first_missing_intervals=first,free_range_complete=holes==0,
                    nonfree_replayed=nonfree,nonfree_replay_sha256=nonfree_digest.hexdigest(),
                    replay_sha256=digest.hexdigest(),
                    scope='Replayed free-edge range only; nonfree targets are separate.')
    finally: db.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edges',type=Path);p.add_argument('database',type=Path)
    p.add_argument('--start-body',type=int,default=0)
    p.add_argument('--stop-body',type=int)
    p.add_argument('--limit',type=int,default=32)
    a=p.parse_args()
    print(json.dumps(audit(FreeIndex(a.edges),a.database,a.start_body,a.stop_body,a.limit),indent=2))


if __name__=='__main__':main()
