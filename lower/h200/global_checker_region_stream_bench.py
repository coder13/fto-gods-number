"""Bounded synthetic benchmark for the streaming union and reference reducer."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter

from extend23 import rename
from global_checker_region_ingest import Region, ingest, export
from global_checker_region_stream import stream
from global_checker_target_ownership import Canonical
from model import play, require, solved, undo


def main():
    rng=Random(230032);can=Canonical();states={}
    while len(states)<64:
        path=[rng.randrange(16) for _ in range(12)]
        state,g=can.key(play(solved,path))
        word=''.join(format(m,'x') for m in rename(can.group[g][0],undo(path)))
        states[state]=word
    region=Region.__new__(Region);region.manifest_sha='synthetic'
    region.bodies=sorted({s[24:] for s in states})
    region.corners=sorted({s[:24] for s in states})
    region.body_ids={b:i for i,b in enumerate(region.bodies)}
    region.corner_ids={c:i for i,c in enumerate(region.corners)}
    with TemporaryDirectory() as td:
        d=Path(td);source=d/'input.tsv'
        lines=['\t'.join((sha256(s).hexdigest(),s.hex(),w))+'\n' for s,w in states.items()]
        results=[]
        for repeats in (1,64):
            source.write_text(''.join(lines*repeats))
            t=perf_counter();best,_=ingest(region,[source])
            ref=d/f'reference-{repeats}';ref.mkdir();refhash=export(region,best,ref)
            reference_seconds=perf_counter()-t
            t=perf_counter();result=stream(region,[source],d/f'stream-{repeats}')
            stream_seconds=perf_counter()-t
            require(result['proven']==len(best)==64 and
                    result['witness_sha256']==refhash['witness_sha256'] and
                    result['mask_sha256']==refhash['mask_sha256'],'reference comparison')
            results.append(dict(rows=64*repeats,unique=64,reference_seconds=reference_seconds,
                                stream_seconds=stream_seconds,cache=result['verification_cache']))
    print(json.dumps(dict(results=results,
                          scope='Synthetic witnesses; excludes region construction and startup.'),indent=2))


if __name__=='__main__':main()
