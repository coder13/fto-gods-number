"""Export the exact unresolved corner coordinates of a frozen body ledger."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path

from global_checker_body_union_refresh import D, sha
from global_checker_region_ingest import Region
from extend23 import check
from model import require

def derive():
    folder=D/'body6576-projected'
    meta=json.loads((folder/'report.json').read_text())
    raw=gzip.decompress((folder/'union.tsv.gz').read_bytes())
    require(sha(raw)==meta['sha256']['union'],'union digest')
    region=Region(D/'independent-region')
    body=region.bodies[6576];known=set()
    for line in raw.decode().splitlines():
        key,x,w=line.split();s=bytes.fromhex(x)
        bi,ci=region.locate(s)
        require(sha(s)==key and bi==6576 and ci not in known,'owned target')
        check(s,tuple(int(c,16) for c in w));known.add(ci)
    require(len(known)==meta['verified'],'union count')
    bits=bytearray(1440);rows=[]
    for ci,corner in enumerate(region.corners):
        s=corner+body
        if ci in known:bits[ci//8]|=1<<(ci%8)
        else:rows.append(f'{ci}\t{sha(s)}\t{s.hex()}\n')
    remaining=''.join(rows).encode()
    require(len(known)+len(rows)==11520,'partition')
    report=dict(body=6576,capacity=11520,verified=len(known),remaining=len(rows),
                union_sha256=sha(raw),mask_sha256=sha(bits),remaining_sha256=sha(remaining),
                scope='Frozen raw body coordinates. Mask bit i%8 in byte i//8 is one for a verified corner. '
                      'Remaining means no witness in this snapshot; not a distance exclusion.')
    return bytes(bits),remaining,report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    p.add_argument('--check',action='store_true');a=p.parse_args()
    bits,rows,report=derive()
    files={'verified.bin.gz':gzip.compress(bits,mtime=0),
           'remaining.tsv.gz':gzip.compress(rows,mtime=0),
           'report.json':(json.dumps(report,indent=2)+'\n').encode()}
    if a.check:
        require(all((a.output/k).read_bytes()==v for k,v in files.items()),'output mismatch')
    else:
        a.output.mkdir(parents=True,exist_ok=False)
        for k,v in files.items():(a.output/k).write_bytes(v)
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
