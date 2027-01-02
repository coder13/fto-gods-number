"""Prepare the puzzle actions and the existing named-family census for the double test."""
import argparse
from pathlib import Path
from struct import pack

from body_census import fixed_edges
from global_checker_route import A,B
from global_checker_strata import ledger
from global_checker_cells import ROOT
from model import frames,group_actions,identity,moves,require,rotations,solved,step


def payload():
    require(__debug__,'enable assertions for fixed_edges')
    known,_ = ledger(None)
    raw = bytearray(solved+b''.join(moves+rotations))
    group = group_actions()
    require(len(group)==len(set(group))==576,'symmetry order')
    swaps=0
    for p,c in group:
        rev = bytes(p.index(i) for i in identity)
        turns = [moves.index(step(rev,step(m,p))) for m in moves]
        images = {turns[i]%8 for i in A}
        require(sorted(turns)==list(range(16)) and images in (set(A),set(B)) and
                {step(c,step(x,p)) for x in frames}==set(frames),'order or frame')
        swaps += images == set(B)
        raw+=p+c+pack('<I',fixed_edges(p,c))
    require(swaps==288,'missing face class symmetry')
    return raw+pack('<I',len(known))+b''.join(sorted(known))


def handoff(minimum):
    """Construct legal, generally long scrambles. No distance claim."""
    from audit_rows import native_end,physical_maps,physical_play
    from positive import convert,stickers32
    from symmetric import realize
    from model import witness
    from run import fmt,parse
    for i,s in enumerate((ROOT/'global-checker-double-candidates.tsv').read_text().splitlines()):
        h,k=s.split()
        if int(h)<minimum:
            continue
        target=bytes.fromhex(k)
        seq=witness(parse(realize(target)),target[:24])
        require(native_end(solved,seq)==target and
                convert.project(physical_play(stickers32.SOLVED,seq,physical_maps()))==target,
                'scramble replay')
        yield f'double{i}\t{k}\t{fmt(seq)}\n'


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path',type=Path)
    parser.add_argument('--handoff',type=int,choices=(4,6),
                        help='instead write verified candidate scrambles at or above this symmetry order')
    args = parser.parse_args()
    if args.handoff:
        args.path.write_text(''.join(handoff(args.handoff)))
    else:
        args.path.write_bytes(payload())
