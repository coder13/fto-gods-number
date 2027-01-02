"""Convert framed constructive scrambles into independently replayed region witnesses."""
import argparse
from hashlib import sha256
from pathlib import Path

from extend23 import check
from global_checker_region_ingest import Region
from model import frames, play, require, undo


def convert(region,targets_path,scrambles_path):
    targets={}
    for line in targets_path.read_text().splitlines():
        key,raw=line.split('\t')
        state=bytes.fromhex(raw)
        require(key not in targets and sha256(state).hexdigest()==key,'target digest')
        region.locate(state)
        targets[key]=state
    out={}
    for line in scrambles_path.read_text().splitlines():
        key,frame,word=line.split('\t')
        require(key in targets and key not in out,'scramble key')
        frame=int(frame)
        require(0<=frame<len(frames) and len(word)<=23 and
                all(c in '0123456789abcdef' for c in word),'framed scramble')
        path=tuple(int(c,16) for c in word)
        state=targets[key]
        require(play(frames[frame],path)==state,'forward frame replay')
        solution=tuple(undo(path))
        require(check(state,solution)==frames[frame],'reverse frame replay')
        out[key]=(state,solution)
    return targets,out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('targets',type=Path)
    p.add_argument('scrambles',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();region=Region(a.region)
    targets,rows=convert(region,a.targets,a.scrambles)
    require(not a.output.exists(),'output must be new')
    with a.output.open('x') as f:
        for key,(state,w) in sorted(rows.items()):
            f.write('\t'.join((key,state.hex(),''.join(format(m,'x') for m in w)))+'\n')
    print(f'{len(rows)} replayed witnesses; {len(targets)-len(rows)} screen targets missing')


if __name__=='__main__':main()
