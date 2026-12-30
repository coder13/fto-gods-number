"""Replay every native reverse-search solution and save the exact residual."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path

from convert import frames,move_maps
from final_words import read


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('targets',type=Path)
    parser.add_argument('words',type=Path)
    parser.add_argument('remaining',type=Path)
    args=parser.parse_args()
    assert len({p.resolve() for p in vars(args).values()})==3
    solutions=read(args.words)
    solved=len(solutions)
    lengths=Counter()
    remaining=0
    digest=sha256()
    with args.targets.open() as src, args.remaining.open('w') as dst:
        for line in src:
            _,_,k,b,j,raw=line.split()
            key=(int(k),bytes.fromhex(b),int(j))
            entry=solutions.pop(key,None)
            if entry is None:
                dst.write(line)
                remaining+=1
                continue
            word,frame=entry
            assert len(word)<=22 and frame in range(12)
            state=bytes.fromhex(raw)
            digest.update(state+bytes([frame,len(word)])+word)
            for m in word:
                state=bytes(move_maps[m](state))
            assert state==frames[frame]
            lengths[len(word)]+=1
    assert not solutions and sum(lengths.values())==solved
    print('solved',solved,'left',remaining,'lengths',sorted(lengths.items()))
    print('sha256',digest.hexdigest())


if __name__=='__main__':
    main()
