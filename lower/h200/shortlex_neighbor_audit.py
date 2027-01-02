"""Independently replay the positive shortlex-neighbor export."""
import argparse,gzip,hashlib,json
from pathlib import Path
from extend23 import check
from global_checker_target_ownership import Canonical
from model import play,require
from shortlex_neighbor_pilot import decode

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('snapshot',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    report=json.loads((a.output/'report.json').read_text())
    raw=gzip.decompress((a.snapshot/'verified.tsv.gz').read_bytes())
    require(hashlib.sha256(raw).hexdigest()==report['source_sha256'],'source digest')
    sources=[(bytes.fromhex(x),decode(w)) for _,x,w in
             (l.split() for l in raw.decode().splitlines())]
    data=gzip.decompress((a.output/'witnesses.tsv.gz').read_bytes())
    require(hashlib.sha256(data).hexdigest()==report['witness_sha256'],'export digest')
    can=Canonical()
    seen=set()
    for line in data.decode().splitlines():
        k,y,w,i,e=line.split()
        k,y=bytes.fromhex(k),bytes.fromhex(y)
        w,e=decode(w),decode(e)
        require(0<=int(i)<len(sources) and len(e) in (1,2) and len(w)<=23,'bounds')
        x,_=sources[int(i)]
        require(play(x,e)==y,'extension provenance')
        check(y,w)
        require(can.key(y)[0]==k and k not in seen,'canonical uniqueness')
        seen.add(k)
    require(len(seen)==report['additional_dual_replayed'],'count')
    print(json.dumps(dict(dual_verified=len(seen),sha256=report['witness_sha256']),indent=2))

if __name__=='__main__':main()
