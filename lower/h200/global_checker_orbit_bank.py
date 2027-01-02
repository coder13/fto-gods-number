"""Select one deterministic prefix witness per source from an orbit export."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path

from extend23 import check
from model import require


def digest(b):return sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('orbit',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--sha256',required=True)
    a=p.parse_args()
    data=gzip.decompress(a.orbit.read_bytes())
    require(digest(data)==a.sha256,'orbit digest')
    chosen={}
    for line in data.decode().splitlines():
        key,raw,w,source,sw,mode,offset=line.split('\t')
        # Select by hash of the entire provenance row, independent of file order.
        score=digest(line.encode())
        if source not in chosen or score<chosen[source][0]:chosen[source]=(score,line)
    require(len(chosen)==256,'source count')
    rows={};proof=[]
    for _,line in sorted(chosen.values()):
        key,raw,w,source,sw,mode,offset=line.split('\t')
        state=bytes.fromhex(raw);word=tuple(int(c,16) for c in w)
        check(state,word)
        k=digest(state)
        require(k not in rows,'duplicate selected state')
        rows[k]=(raw,w);proof.append(line)
    require(not a.output.exists(),'fresh output')
    a.output.mkdir(parents=True)
    sample=''.join(f'{k}\t{s}\t{w}\n' for k,(s,w) in sorted(rows.items())).encode()
    provenance=('\n'.join(sorted(proof))+'\n').encode()
    (a.output/'witnesses.tsv.gz').write_bytes(gzip.compress(sample,mtime=0))
    (a.output/'provenance.tsv.gz').write_bytes(gzip.compress(provenance,mtime=0))
    report=dict(source_sha256=a.sha256,selected=len(rows),witness_sha256=digest(sample),
                provenance_sha256=digest(provenance),
                scope='One positive per source; no global novelty claim.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
