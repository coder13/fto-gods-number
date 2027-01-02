"""Freeze a versioned, self-contained copy of selected family certificates."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil

HERE=Path(__file__).resolve().parent
BUNDLE=HERE/'families/bundle'

def sha(b): return hashlib.sha256(b).hexdigest()

def main(out,exclude):
    manifest=json.loads((BUNDLE/'manifest.json').read_text())
    assert all(str(i) in manifest for i in exclude)
    manifest={k:v for k,v in manifest.items() if int(k) not in exclude}
    assert len({v['body'] for v in manifest.values()})==len(manifest)
    out.mkdir(parents=True,exist_ok=False)
    for k,v in manifest.items():
        for filename,field in ((f'{k}.txt.gz','ledger_sha256'),(f'Family{k}.lean.gz','lean_sha256')):
            source=BUNDLE/filename
            assert sha(gzip.decompress(source.read_bytes()))==v[field]
            shutil.copyfile(source,out/filename)
    raw=(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode()
    (out/'manifest.json').write_bytes(raw)
    print('families',len(manifest),'fixed-body rows',sum(v['rows'] for v in manifest.values()),
          'manifest SHA-256',sha(raw))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    p.add_argument('--exclude',type=int,nargs='*',default=[])
    a=p.parse_args()
    main(a.out.resolve(),set(a.exclude))
