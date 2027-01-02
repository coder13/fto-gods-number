"""Bounded independent controls for free-edge target indexing and union."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sqlite3
from tempfile import TemporaryDirectory

from extend23 import check, rename
from global_checker_free_index import FreeIndex, controls
from global_checker_free_audit import audit
from global_checker_free_union import ingest
from model import play, require, solved, undo


def run(edge_path):
    index=FreeIndex(edge_path)
    report=controls(index)
    rng=Random(230024)
    with TemporaryDirectory() as td:
        root=Path(td);paths=[];expected={}
        for j in range(2):
            path=root/f'input{j}.tsv';paths.append(path)
            with path.open('w') as f:
                for n in range(8):
                    path_moves=[rng.randrange(16) for _ in range(n)]
                    x=play(solved,path_moves)
                    sol=undo(path_moves)
                    for g in (0,rng.randrange(576)):
                        y=index.canonical.apply(x,g)
                        w=rename(index.canonical.group[g][0],sol)
                        word=''.join(format(m,'x') for m in w)
                        # Brute full-state minimization is independent of the
                        # edge-first fast canonicalization.
                        key,_=index.canonical.brute(y)
                        expected[key]=True
                        f.write('\t'.join((sha256(y).hexdigest(),y.hex(),word))+'\n')
        a=ingest(index,paths,root/'a')
        b=ingest(index,paths[::-1]+paths,root/'b')
        def read(out):
            db=sqlite3.connect(out/'union.sqlite')
            try: return dict(db.execute('SELECT key,scramble FROM witnesses'))
            finally: db.close()
        x,y=read(root/'a'),read(root/'b')
        require(x==y and len(x)==len(expected),'union equality')
        require(b['events'][-1]['new']==0,'repeat gain')
        for key,word in x.items():
            state=index.decode(int.from_bytes(key[1:],'big')) if key[:1]==b'F' else key[1:]
            require(state in expected,'canonical target')
            check(state,tuple(int(c,16) for c in word))
        audited=audit(index,root/'a'/'union.sqlite',limit=2)
        require(audited['proven']==a['free_proven'] and
                audited['nonfree_replayed']==a['nonfree_proven'] and
                audited['unknown']+audited['proven']==index.total,'audit counts')
        db=sqlite3.connect(root/'a'/'union.sqlite')
        db.execute("UPDATE witnesses SET n=24,scramble=? WHERE key=(SELECT key FROM witnesses LIMIT 1)",
                   ('0'*24,))
        db.commit();db.close()
        try:
            audit(index,root/'a'/'union.sqlite')
        except ValueError:
            pass
        else:
            raise AssertionError('corrupt certificate accepted')
        return dict(index=report,union=a,reverse_and_repeat=True,
                    brute_checked=len(expected),corruption_rejected=True)


if __name__=='__main__':
    import argparse,json
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('edges',type=Path)
    print(json.dumps(run(p.parse_args().edges),indent=2))
