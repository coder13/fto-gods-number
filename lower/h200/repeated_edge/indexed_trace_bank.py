"""Freeze indexed gap witnesses for repeatable bounded bridge experiments."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from dual_replay import DualVerifier
from global_checker_index_residual import reconcile, GAPS
from model import corner_tree, frames, play

def sha(data):return hashlib.sha256(data).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path);p.add_argument('transfers',type=Path,nargs='+')
    a=p.parse_args()
    if a.output.exists() or a.output.with_suffix('.json').exists():p.error('fresh output required')
    _,_,hits=reconcile(193)
    known={k:tuple(int(c,16) for c in w) for k,w in hits.items()}
    bindings=[]
    for folder in a.transfers:
        meta=json.loads((folder/'report.json').read_text())
        raw=gzip.decompress((folder/'transfers.tsv.gz').read_bytes())
        if sha(raw)!=meta['transfers_sha256']:raise ValueError('transfer digest')
        bindings.append(dict(raw_sha256=sha(raw),report_sha256=sha((folder/'report.json').read_bytes())))
        for line in raw.decode().splitlines():
            r,i,w,*_=line.split();key=int(r),int(i);w=tuple(int(c,16) for c in w)
            if key not in known or (len(w),w)<(len(known[key]),known[key]):known[key]=w
    bodies=[bytes.fromhex(l.split()[0]) for l in GAPS.read_text().splitlines()]
    corners=sorted(corner_tree())
    with DualVerifier(3,reverse_physical=True) as dual:
        for (r,i),w in known.items():
            x=corners[i]+bodies[r]
            if len(w)>23 or play(x,w) not in frames:raise ValueError('source replay')
            dual.add(x,w)
        dual.verify()
    raw=''.join(f'{r}\t{i}\t{"".join(format(m,"x") for m in w)}\n'
                for (r,i),w in sorted(known.items())).encode()
    data=gzip.compress(raw,mtime=0);a.output.write_bytes(data)
    report=dict(rows=len(known),index_sha256=sha(GAPS.read_bytes()),raw_sha256=sha(raw),
                gzip_sha256=sha(data),transfers=bindings,scope='Indexed positive witnesses only.')
    a.output.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
