"""Stream positive region witnesses into a sparse, deterministic SQLite union."""
import argparse
from functools import lru_cache
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sqlite3
from time import perf_counter

from extend23 import check
from global_checker_region_ingest import Region, NC
from model import require

UPSERT = """INSERT INTO witnesses(id,n,w) VALUES(?,?,?)
ON CONFLICT(id) DO UPDATE SET n=excluded.n,w=excluded.w
WHERE excluded.n<witnesses.n OR (excluded.n=witnesses.n AND excluded.w<witnesses.w)"""


def digest_file(path):
    h=sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
    return h.hexdigest()


def stream(region,paths,out):
    start=perf_counter()
    require(not out.exists(),'output must be new')
    out.mkdir(parents=True)
    db=sqlite3.connect(out/'union.sqlite')
    try:
        db.execute('CREATE TABLE witnesses(id INTEGER PRIMARY KEY,n INTEGER NOT NULL,w TEXT NOT NULL)')
        @lru_cache(maxsize=65536)
        def verify(state,word):
            w=tuple(int(x,16) for x in word)
            check(state,w)
        events=[]
        for path in paths:
            before=db.execute('SELECT count(*) FROM witnesses').fetchone()[0]
            total=0;batch=[]
            opener=gzip.open if path.suffix=='.gz' else open
            with opener(path,'rt') as f:
                for line in f:
                    key,raw,word=line.rstrip('\n').split('\t')
                    state=bytes.fromhex(raw)
                    require(sha256(state).hexdigest()==key,'state digest')
                    require(len(word)<=23 and all(x in '0123456789abcdef' for x in word),'scramble')
                    b,c=region.locate(state)
                    verify(state,word)
                    batch.append((b*NC+c,len(word),word));total+=1
                    if len(batch)==4096:
                        db.executemany(UPSERT,batch);batch.clear();db.commit()
            if batch:db.executemany(UPSERT,batch);db.commit()
            after=db.execute('SELECT count(*) FROM witnesses').fetchone()[0]
            events.append(dict(source=path.name,sha256=digest_file(path),rows=total,
                               new=after-before,duplicates=total-(after-before)))
        count=db.execute('SELECT count(*) FROM witnesses').fetchone()[0]
        masks=bytearray(len(region.bodies)*(NC//8))
        witness_hash=sha256()
        with (out/'witnesses.tsv.gz').open('wb') as raw:
            with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as gz:
                for id,n,w in db.execute('SELECT id,n,w FROM witnesses ORDER BY id'):
                    b,c=divmod(id,NC)
                    require(0<=b<len(region.bodies) and len(w)==n,'stored target')
                    masks[b*(NC//8)+c//8] |= 1<<(c%8)
                    state=region.corners[c]+region.bodies[b]
                    line='\t'.join((sha256(state).hexdigest(),state.hex(),w))+'\n'
                    data=line.encode();gz.write(data);witness_hash.update(data)
        (out/'proven.bin.gz').write_bytes(gzip.compress(masks,mtime=0))
        report=dict(region_manifest_sha256=region.manifest_sha,positions=len(region.bodies)*NC,
                    proven=count,unknown=len(region.bodies)*NC-count,events=events,
                    verification_cache=verify.cache_info()._asdict(),
                    witness_sha256=witness_hash.hexdigest(),mask_sha256=sha256(masks).hexdigest(),
                    seconds=perf_counter()-start,
                    scope='Only supplied positive witnesses; unknowns are not exclusions.')
        (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        return report
    finally:
        db.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('output',type=Path)
    p.add_argument('witnesses',type=Path,nargs='*')
    a=p.parse_args()
    print(json.dumps(stream(Region(a.region),a.witnesses,a.output),indent=2))


if __name__=='__main__':main()
