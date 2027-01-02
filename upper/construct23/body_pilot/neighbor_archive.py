"""Verify archived partial-neighbor sources; optionally replay Lean."""
import argparse,gzip,hashlib,json,os,subprocess,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def main(folder,compile):
    manifest=json.loads((folder/'lean/manifest.json').read_text())
    with tempfile.TemporaryDirectory() as tmp:
        for name,digest in manifest.items():
            raw=gzip.decompress((folder/'lean'/(name+'.lean.gz')).read_bytes())
            assert hashlib.sha256(raw).hexdigest()==digest
            src=Path(tmp)/(name+'.lean');src.write_bytes(raw)
            if compile:
                p=subprocess.run(['lake','env','lean','-j1',str(src)],cwd=ROOT/'lean',
                                 text=True,capture_output=True)
                assert p.returncode==0,(name,p.stdout,p.stderr)
                assert all('depends on axioms: [propext, Classical.choice, Quot.sound]' in l
                           for l in (p.stdout+p.stderr).splitlines())
    print(json.dumps(dict(modules=len(manifest),hashes_verified=True,lean_replayed=compile),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--compile',action='store_true')
    a=p.parse_args();main(a.folder,a.compile)
