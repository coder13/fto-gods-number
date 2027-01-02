"""Ingest positive witnesses into the full free-edge target namespace.

All source states and transported scrambles are replayed in both models.
Nonfree targets are retained separately by their full canonical state.
No absence is interpreted as an exclusion.
"""
import argparse
from functools import lru_cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

from extend23 import check, rename
from global_checker_free_index import FreeIndex
from global_checker_target_schedule import EDGE_SHA256
from global_checker_region_stream import digest_file
from model import require

UPSERT = """INSERT INTO witnesses(key, n, scramble) VALUES(?,?,?)
ON CONFLICT(key) DO UPDATE SET n=excluded.n,scramble=excluded.scramble
WHERE excluded.n<witnesses.n OR
(excluded.n=witnesses.n AND excluded.scramble<witnesses.scramble)"""


def ingest(index, paths, output):
    require(not output.exists(), 'output must be new')
    output.mkdir(parents=True)
    db=sqlite3.connect(output/'union.sqlite')
    width=(index.total.bit_length()+7)//8
    try:
        db.execute('CREATE TABLE witnesses(key BLOB PRIMARY KEY,n INTEGER NOT NULL,'
                   'scramble TEXT NOT NULL) WITHOUT ROWID')
        db.execute('CREATE TABLE metadata(name TEXT PRIMARY KEY,value TEXT NOT NULL)')
        db.executemany('INSERT INTO metadata VALUES(?,?)',
                       [('version','free-index-v1'),('edge_sha256',EDGE_SHA256),
                        ('free_total',str(index.total))])
        @lru_cache(maxsize=65536)
        def verified(state, word):
            moves=tuple(int(c,16) for c in word)
            check(state,moves)
        @lru_cache(maxsize=65536)
        def normalize(state, word):
            # canonical.key returns the symmetry carrying the source to key.
            key,g=index.canonical.key(state)
            index.validate(key)
            transported=''.join(format(m,'x') for m in rename(
                index.canonical.group[g][0], [int(c,16) for c in word]))
            verified(state,word)
            verified(key,transported)
            if key[24:36] in index.edge_ids:
                target=index.encode(key,False)
                return b'F'+target.to_bytes(width,'big'),transported
            # This key is the full canonical state, not an approximate hash.
            return b'N'+key,transported
        events=[]
        for path in paths:
            before=db.execute('SELECT count(*) FROM witnesses').fetchone()[0]
            opener=gzip.open if path.suffix=='.gz' else open
            rows=0;batch=[]
            with opener(path,'rt') as f:
                for line in f:
                    digest,raw,word=line.rstrip('\n').split('\t')
                    state=bytes.fromhex(raw)
                    require(len(state)==60 and sha256(state).hexdigest()==digest,'source digest')
                    require(len(word)<=23 and all(c in '0123456789abcdef' for c in word),
                            'source scramble')
                    key,w=normalize(state,word)
                    batch.append((key,len(w),w));rows+=1
                    if len(batch)==4096:
                        db.executemany(UPSERT,batch);db.commit();batch.clear()
            if batch: db.executemany(UPSERT,batch);db.commit()
            after=db.execute('SELECT count(*) FROM witnesses').fetchone()[0]
            events.append(dict(source=str(path),sha256=digest_file(path),rows=rows,new=after-before,
                               duplicates=rows-(after-before)))
        counts=dict(db.execute('SELECT hex(substr(key,1,1)),count(*) FROM witnesses '
                               'GROUP BY substr(key,1,1)'))
        free=counts.get('46',0);nonfree=counts.get('4E',0)
        require(free+nonfree==db.execute('SELECT count(*) FROM witnesses').fetchone()[0],
                'key namespace')
        report=dict(free_proven=free,nonfree_proven=nonfree,free_total=index.total,
                    free_unknown=index.total-free,events=events,
                    scope='Supplied positive certificates only. Nonfree targets have separate keys.')
        (output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        return report
    finally:
        db.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edges',type=Path);p.add_argument('output',type=Path)
    p.add_argument('witnesses',type=Path,nargs='+')
    a=p.parse_args()
    print(json.dumps(ingest(FreeIndex(a.edges),a.witnesses,a.output),indent=2))


if __name__=='__main__':main()
