"""Extract the ≤18-turn portion of the rewritten source ledgers."""
import argparse,gzip,hashlib,json,sys
from collections import Counter,defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE/'body_pilot'),str(ROOT/'lower/h200')]
from wave_neighbor_cover import bundles

def sha(b):return hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser()
p.add_argument('improved',type=Path);p.add_argument('--output',type=Path,required=True)
p.add_argument('--stage',type=int,default=282);a=p.parse_args()
changes=defaultdict(dict)
for l in a.improved.read_text().splitlines():
    r,i,w=l.split('\t')
    if len(w)<=18: changes[r][int(i)]=w or '-'
rows=[]; bodies={}; hashes={}; mins=Counter()
for folder in bundles(a.stage):
    for r,rec in json.loads((folder/'manifest.json').read_text()).items():
        raw=gzip.decompress((folder/f'{r}.txt.gz').read_bytes())
        assert sha(raw)==rec['ledger_sha256'] and r not in hashes
        hashes[r]=sha(raw)
        lines=raw.decode().splitlines(); body=bytes.fromhex(rec['body'])
        assert lines[0]=='FTO1 '+body.hex() and len(lines)==11521
        best=99
        for i,w in enumerate(lines[1:]):
            w=changes[r].get(i,w)
            n=0 if w=='-' else len(w)
            if n<=18:
                rows.append((r,i,w));best=min(best,n)
        if best<=18:bodies[r]=body.hex();mins[best]+=1
assert len(hashes)==a.stage
a.output.mkdir(parents=True,exist_ok=False)
(a.output/'words.tsv').write_text(''.join(f'{r}\t{i}\t{w}\n' for r,i,w in rows))
(a.output/'bodies.json').write_text(json.dumps(bodies,indent=2,sort_keys=True)+'\n')
(a.output/'sources.json').write_text(json.dumps(hashes,indent=2,sort_keys=True)+'\n')
print('words',len(rows),'bodies',len(bodies),'minima',dict(sorted(mins.items())))
