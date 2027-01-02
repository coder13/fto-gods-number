"""Exercise four rejection paths against a freshly completed 1,448-body run.

Receipts and generated proofs are never edited. The first family of group
zero is chosen to make a swapped body fail at Lean type-checking time.
"""
import argparse
from pathlib import Path
import os
import subprocess
from tempfile import TemporaryDirectory

from model import require
from orbit_check import LIB, assertions, inputs, tsv


def reject(feed, directory):
    _, groups = inputs(feed,directory)
    group = 'OrbitFeed.Group0000'
    rows = groups[group]
    source = (directory/'OrbitFeed/Group0000.lean').read_bytes()
    env = dict(os.environ, LEAN_PATH=str(directory)+os.pathsep+str(LIB), LEAN_NUM_THREADS='1')
    def check(data):
        return subprocess.run(['lean','-j1','--stdin'],cwd=directory,input=data,env=env,
                              stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    valid = check(source+assertions(rows))
    require(valid.returncode==0 and b'sorry' not in valid.stdout,'valid control failed')
    # Keep the name of the first theorem and ask it to solve a different body.
    wrong = [dict(rows[0],body=rows[1]['body'])]
    bad = check(source+assertions(wrong))
    require(bad.returncode!=0 and b'mismatch' in bad.stdout.lower(),'swapped body did not fail as expected')
    # Flip a move on the first representative, preserving all metadata.
    pos = source.index(b'0x',source.index(b'private def words'))
    end = source.index(b',',pos)
    v = int(source[pos:end],16)
    other = (v & ~255) | ((v+1)&15)
    bad = check(source[:pos]+hex(other).encode()+source[end:]+assertions(rows))
    require(bad.returncode!=0 and b'error:' in bad.stdout,'damaged replay accepted')
    with TemporaryDirectory() as name:
        out = Path(name)
        index = (directory/'index.tsv').read_text()
        (out/'modules.txt').write_bytes((directory/'modules.txt').read_bytes())
        def rejected(data,why):
            (out/'index.tsv').write_text(data)
            try:
                inputs(feed,out)
            except ValueError as exc:
                require(str(exc)==why,'unexpected error '+str(exc))
                return
            raise ValueError('invalid index accepted')
        rejected(index.rstrip().rsplit('\n',1)[0]+'\n','need all 1448 families')
        first = tsv(directory/'index.tsv')[0]
        rejected(index.replace(first['sha256'],'0'*64,1),'wrong ledger')
    print('passed control, rejected wrong body, changed move, missing family and bad ledger digest')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('feed',type=Path)
    p.add_argument('directory',type=Path)
    a=p.parse_args()
    reject(a.feed.resolve(),a.directory.resolve())
