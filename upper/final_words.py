"""Replay and archive individual tail solutions in native move order."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from argparse import ArgumentParser
from convert import move_maps, frames
from tail_requests import records, answers

ARCHIVE=Path(__file__).parent/'results'/'tail-words.tsv'
RUNS=['tail14','tail15','tailEarly','tailNext','tailFar','tailMiddle',
      'tailFinal','tailAfter16','tailCPU']


def collect(expected=40479, runs=RUNS):
    words={}
    for folder in runs:
        n=len(words)
        for key,solution in answers(Path(folder)):
            assert key not in words
            words[key]=solution
        print(folder,'replayed',len(words)-n,'remaining',expected-len(words),flush=True)
    return words


def read(path=ARCHIVE):
    words={}
    for line in Path(path).read_text().splitlines():
        k,b,j,f,w=line.split('\t')
        key=int(k),bytes.fromhex(b),int(j)
        assert key not in words
        words[key]=bytes.fromhex(''.join('0'+c for c in w)),int(f)
    return words


def audit(words,expected=40479):
    digest=sha256()
    lengths=Counter()
    assert len(words)==expected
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
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--collect',action='store_true')
    parser.add_argument('--archive',type=Path,default=ARCHIVE)
    parser.add_argument('--expected',type=int,default=40479)
    parser.add_argument('folders',nargs='*')
    args=parser.parse_args()
    if args.collect:
        data=collect(args.expected,args.folders or RUNS)
        audit(data.copy(),args.expected)
        with args.archive.open('w') as out:
            for (k,b,j),(w,f) in sorted(data.items()):
                print(k,b.hex(),j,f,''.join(f'{m:x}' for m in w),sep='\t',file=out)
        assert read(args.archive)==data
    else:
        assert not args.folders
        audit(read(args.archive),args.expected)
