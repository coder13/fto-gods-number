"""Freeze the materialized local comparison bank using complete site states."""
import gzip
import hashlib
import json
from pathlib import Path
from finalize import HERE,ROOT,canonical,corner_tree

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    top=HERE.parent
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').open()]
    corners=sorted(corner_tree())
    files=[top/'wave_direct.tsv',top/'wave_gaps.tsv',top/'extend_gaps.tsv',*top.glob('*_hits.tsv')]
    states=set()
    for file in files:
        for l in file.open():
            r,i=map(int,l.split()[:2])
            states.add(canonical(corners[i]+bytes.fromhex(rows[r][0])))
    raw=''.join(s.hex()+'\n' for s in sorted(states)).encode()
    bundle=(top/'families/bundle/manifest.json').read_bytes()
    for name,data in [('local-indexed.tsv.gz',gzip.compress(raw,mtime=0)),
                      ('local-bundle-manifest.json',bundle)]:
        with (HERE/name).open('xb') as f:f.write(data)
    meta=dict(indexed_full_states=len(states),indexed_sha256=sha(raw),
              bundle_sha256=sha(bundle),files={f.name:sha(f.read_bytes()) for f in sorted(files)})
    with (HERE/'local-snapshot.json').open('x') as f:json.dump(meta,f,indent=2,sort_keys=True);f.write('\n')
    print('indexed',len(states),'sha256',sha(raw))

if __name__=='__main__':main()
