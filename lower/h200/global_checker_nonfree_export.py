"""Export replayed nonfree union witnesses to sparse scheduled addresses."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

from extend23 import check
from global_checker_free_index import FreeIndex
from global_checker_nonfree_index import NonfreeIndex
from global_checker_target_schedule import EDGE_SHA256
from model import require


def export(index,database,output):
    require(not output.exists(),'output must be new')
    db=sqlite3.connect(database.resolve().as_uri()+'?mode=ro',uri=True)
    try:
        meta=dict(db.execute('SELECT name,value FROM metadata'))
        require(meta==dict(version='free-index-v1',edge_sha256=EDGE_SHA256,
                           free_total=str(index.free.total)),'union metadata')
        count=0;digest=sha256()
        with output.open('xb') as raw:
            with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as out:
                for key,n,word in db.execute("SELECT key,n,scramble FROM witnesses "
                                             "WHERE key>=? AND key<? ORDER BY key",(b'N',b'O')):
                    require(len(key)==61,'nonfree key')
                    state=key[1:]
                    address=index.encode(state,False)
                    require(index.decode(address)==state,'address round trip')
                    require(n==len(word)<=23 and all(c in '0123456789abcdef' for c in word),
                            'scramble')
                    check(state,tuple(int(c,16) for c in word))
                    line=f'{address}\t{state.hex()}\t{word}\n'.encode()
                    out.write(line);digest.update(line);count+=1
        return dict(targets=count,uncompressed_sha256=digest.hexdigest(),
                    order='canonical full state byte order',
                    scope='Nonfree targets only; no novelty against other inventories claimed.')
    finally: db.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edges',type=Path);p.add_argument('database',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    print(json.dumps(export(NonfreeIndex(FreeIndex(a.edges),a.edges),a.database,a.output),
                     indent=2))


if __name__=='__main__':main()
