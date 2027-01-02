"""Freeze the external review inputs used by the shared-edge audit."""
import argparse,gzip,hashlib,io,json,tarfile
from pathlib import Path
from extend23 import check
from model import require

def digest(b):return hashlib.sha256(b).hexdigest()
def run(review,out):
    require(not (out/'manifest.json').exists(),'fresh freeze')
    files={name:(review/'revisit/input'/name).read_bytes() for name in
           ('syms','roots','A428','trit1','core0','core1','home','full82')}
    tar=io.BytesIO()
    with tarfile.open(fileobj=tar,mode='w') as t:
        for name,b in sorted(files.items()):
            i=tarfile.TarInfo(name);i.size=len(b);i.mode=0o644;i.mtime=0
            t.addfile(i,io.BytesIO(b))
    direct={}
    sources={}
    for name in ('firstpass.tsv','retry-snapshot.tsv','timeout-solutions.tsv'):
        raw=(review/'revisit'/name).read_bytes();sources[name]=digest(raw)
        for l in raw.decode().splitlines():
            h,x,w=l.split();s=bytes.fromhex(x)
            require(digest(s)==h,'direct hash')
            check(s,tuple(int(m,16) for m in w))
            if x not in direct or (len(w),w)<(len(direct[x]),direct[x]):direct[x]=w
    require(len(direct)==11446,'frozen direct count')
    outputs={'packed-input.tar.gz':gzip.compress(tar.getvalue(),mtime=0),
      'direct.tsv.gz':gzip.compress(''.join(f'{digest(bytes.fromhex(x))}\t{x}\t{w}\n'
                       for x,w in sorted(direct.items())).encode(),mtime=0),
      'repeat-plan.json':(review/'gpu/data/repeat-plan.json').read_bytes(),
      'repeat-bodies.bin':(review/'gpu/data/repeat-bodies').read_bytes(),
      'repeat.tsv.gz':gzip.compress((review/'gpu/repeat.tsv').read_bytes(),mtime=0),
      'repeat-report.json':(review/'gpu/repeat.json').read_bytes()}
    require(len(json.loads(outputs['repeat-plan.json']))==48,'plan')
    for name,b in outputs.items():(out/name).write_bytes(b)
    manifest=dict(scope='Frozen review inventory only. Packed and full-family entries rely on the review certificates; direct witnesses independently replayed.',
       direct_count=len(direct),source_sha256=sources,
       packed_members={k:digest(v) for k,v in files.items()},
       sha256={k:digest(v) for k,v in outputs.items()})
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('review',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();print(json.dumps(run(a.review,a.output),indent=2))
