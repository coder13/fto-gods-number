"""Verify copied independent input and reconstruct each sampled full state."""
import gzip
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def sha(b):return hashlib.sha256(b).hexdigest()
m=json.loads((HERE/'manifest.json').read_text())
data={}
for name,digest in m['sha256'].items():
    p=HERE/name
    raw=p.read_bytes() if p.exists() else gzip.decompress((HERE/(name+'.gz')).read_bytes())
    assert sha(raw)==digest
    data[name]=[line.split() for line in raw.decode().splitlines()]
bodies={int(i):bytes.fromhex(s) for i,s in data['bodies.tsv']}
corners={int(i):bytes.fromhex(s) for i,s in data['corners.tsv']}
targets={a:bytes.fromhex(s) for a,s in data['targets.tsv']}
assert len(bodies)==8192 and len(corners)==11520 and len(targets)==64
for a,e,b,c in data['provenance.tsv']:
    s=corners[int(c)]+bodies[int(e)*256+int(b)]
    assert targets[a]==s and sha(s)==a
print('verified immutable input hashes and 64 reconstructed full states')
