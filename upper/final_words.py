"""Replay and archive the last 40,479 solutions in native move order."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
from convert import move_maps, frames
from tail_requests import records, answers

ARCHIVE=Path(__file__).parent/'results'/'tail-words.tsv'
RUNS=['tail14','tail15','tailEarly','tailNext','tailFar','tailMiddle',
      'tailFinal','tailAfter16','tailCPU']


def collect():
    words={}
    for folder in RUNS:
        n=len(words)
        for key,solution in answers(Path(folder)):
            assert key not in words
            words[key]=solution
        print(folder,'replayed',len(words)-n,'remaining',40479-len(words),flush=True)
    return words


def read():
    words={}
    for line in ARCHIVE.read_text().splitlines():
        k,b,j,f,w=line.split('\t')
        key=int(k),bytes.fromhex(b),int(j)
        assert key not in words
        words[key]=bytes.fromhex(''.join('0'+c for c in w)),int(f)
    return words


def audit(words):
    digest=sha256()
    lengths=Counter()
    assert len(words)==40479
    for _,_,k,b,j,target in records():
        w,f=words.pop((k,b,j))
        assert len(w)<=22 and f in range(12)
        x=target
        for m in w:
            x=bytes(move_maps[m](x))
        assert x==frames[f]
        lengths[len(w)]+=1
        digest.update(target+bytes([f,len(w)])+w)
    assert not words
    print('lengths',sorted(lengths.items()),'sha256',digest.hexdigest())


if __name__=='__main__':
    if sys.argv[1:]==['--collect']:
        data=collect()
        audit(data.copy())
        with ARCHIVE.open('w') as out:
            for (k,b,j),(w,f) in sorted(data.items()):
                print(k,b.hex(),j,f,''.join(f'{m:x}' for m in w),sep='\t',file=out)
        assert read()==data
    else:
        assert not sys.argv[1:]
        audit(read())
