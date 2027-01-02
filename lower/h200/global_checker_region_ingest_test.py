"""Positive and duplicate controls on a small synthetic target region."""
from hashlib import sha256
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory

from extend23 import check, rename
from global_checker_region_ingest import Region, ingest, export
from global_checker_target_ownership import Canonical
from global_checker_region_stream import stream
from model import play, require, solved, undo


def main():
    can=Canonical()
    path=[0,3,5,8,2,11,4,14,6,1,9,12,7,2,13]
    raw=play(solved,path)
    state,g=can.key(raw)
    word=tuple(rename(can.group[g][0],undo(path)))
    check(state,word)
    longer=word+(0,8)
    check(state,longer)
    region=Region.__new__(Region)
    region.manifest_sha='synthetic'
    region.bodies=[state[24:]];region.corners=[state[:24]]
    region.body_ids={state[24:]:0};region.corner_ids={state[:24]:0}
    key=sha256(state).hexdigest()
    with TemporaryDirectory() as td:
        d=Path(td);a=d/'a.tsv';b=d/'b.tsv'
        def row(w):
            return '\t'.join([key,state.hex(),''.join(format(m,'x') for m in w)])+'\n'
        a.write_text(row(longer));b.write_text(row(word))
        forward,events=ingest(region,[a,b])
        reverse,_=ingest(region,[b,a])
        repeat,_=ingest(region,[a,b,a,b])
        require(forward==reverse==repeat and len(forward)==1,'union control')
        require(forward[(0,0)]==(len(word),word),'best witness')
        require([e['new'] for e in events]==[1,0],'increment control')
        export(region,forward,d)
        compressed,_=ingest(region,[d/'witnesses.tsv.gz',a])
        require(compressed==forward,'compressed ledger replay')
        first=stream(region,[a,b,a],d/'stream')
        second=stream(region,[b,a,b],d/'reverse')
        require(first['proven']==second['proven']==1 and
                first['witness_sha256']==second['witness_sha256'] and
                first['mask_sha256']==second['mask_sha256'],'stream reverse union')
        require([e['new'] for e in first['events']]==[1,0,0],'stream increments')
        require((d/'stream'/'witnesses.tsv.gz').read_bytes()==
                (d/'witnesses.tsv.gz').read_bytes(),'stream reference output')
    print('Synthetic dual-model positive, duplicate and reverse controls passed.')


if __name__=='__main__':main()
