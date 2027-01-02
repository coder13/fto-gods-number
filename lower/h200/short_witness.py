"""Turn a positive solution into a short scramble in the standard frame."""
from argparse import ArgumentParser
from pathlib import Path
import sys
from positive import convert, stickers32, make, orbits
from model import require, play, solved, step, frames, undo, witness
from run import parse


def replay(targets, solutions, complete=False, axis=None):
    require(__debug__, 'enable Python assertions')
    moves = stickers32.moves()
    names = {bytes(v):k for k,v in moves.items()}
    by_native = {convert.move(k):v for k,v in moves.items()}
    rotations = list(stickers32.frames())
    if axis is None:
        base = make()
    else:
        from axis import catalog
        require(axis>=0,'negative catalogue index')
        base = list(catalog())[axis][0]
    root = play(solved,parse(base))
    groups = {min(g):len(g) for g in orbits(base)}
    starts = {}
    for line in targets.read_text().splitlines():
        if axis is None:
            raw,size,c = line.split()
        else:
            raw,index,c,body = line.split()
            require(int(index)==axis and body==root[24:].hex(),'wrong catalogue entry')
            size=1
        require(raw not in starts and groups[c]==int(size),'target mismatch')
        starts[raw] = c
    for line in solutions.read_text().splitlines():
        raw,word = line.split('\t')
        c = starts.pop(raw)
        expected = bytes.fromhex(c)+root[24:]
        long = witness(parse(base),bytes.fromhex(c))
        require(play(solved,long)==expected,'long scramble mismatch')
        start = bytes(map(int,raw))
        physical = stickers32.SOLVED
        for m in long:
            physical = step(physical,by_native[m])
        require(convert.project(physical)==expected,'long geometric scramble')
        require(start in {step(physical,p) for p in rotations},'wrong start')
        final = start
        for token in word.split():
            final = step(final,moves[token])
        native,w,f = convert.record(line)
        require(play(native.to_bytes(60,'little'),w)==frames[f],'native solution')
        # Choose a whole-puzzle rotation taking the actual solved endpoint
        # to the standard frame. Conjugate each inverse move by that rotation.
        rot, = [p for p in rotations if step(final,p)==stickers32.SOLVED]
        inv = bytes(rot.index(i) for i in range(72))
        scramble = []
        state = stickers32.SOLVED
        for token in reversed(word.split()):
            m = moves[token]
            back = step(m,m)
            name = names[step(inv,step(back,rot))]
            scramble.append(name)
            state = step(state,moves[name])
        require(state==step(start,rot),'geometric scramble mismatch')
        path = list(map(convert.move,scramble))
        x = play(solved,path)
        require(x==convert.project(state) and play(x,undo(path))==solved,'native scramble')
        print(c,len(path),' '.join(scramble),sep='\t')
    require(not complete or not starts,'missing solutions')
    print('unresolved',len(starts),file=sys.stderr)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('targets',type=Path)
    ap.add_argument('solutions',type=Path)
    ap.add_argument('--complete',action='store_true')
    ap.add_argument('--axis',type=int,help='fixed-corner catalogue index')
    args=ap.parse_args()
    replay(args.targets,args.solutions,args.complete,args.axis)
