"""Verify Group Theory's fixed four-body pullbacks against the review's frozen panel."""
import sys, os, gzip, hashlib, json, itertools
from collections import defaultdict
from pathlib import Path
here = Path(__file__).resolve().parent
root = here.parent
H = Path(os.environ.get("FTO_H200", str(Path(__file__).resolve().parents[3]/'lower/h200')))
sys.path.insert(0,str(H))
from model import play,undo
from audit_rows import corners
from extend23 import check
folder = H/'center-fibers-audit'
meta = json.loads((folder/'portfolio-pullback-five.json').read_text())
def decode(s):return [int(i,16) for i in s]
def raw(p,digest):
    b=gzip.decompress(p.read_bytes())
    assert hashlib.sha256(b).hexdigest()==digest
    return b
masks=json.loads(raw(folder/'portfolio-five-pullback-masks.json.gz',meta['mask_sha256']))
bank=json.loads(raw(folder/'portfolio-five-certificates.json.gz',meta['certificate_sha256']))
dest={bytes.fromhex(t['body']):t['words'] for t in bank['destinations']}
src={str(t['slice'])+'/'+str(t['sample']):bytes.fromhex(t['body']) for t in json.loads((root/'panel/manifest.json').read_text())['bodies']}
cs=sorted(corners());ids={v:i for i,v in enumerate(cs)}
assert len(cs)==len(ids)==11520
def read(data):
    out={}
    for line in data.decode().splitlines():
        k,i,w=line.split()
        out[k,int(i)]=len(w)
    return out
six=read(raw(root/'panel/witnesses.tsv.gz',json.loads((root/'panel/summary.json').read_text())['ledger']))
prev=read(gzip.decompress((root/'audit/previous.tsv.gz').read_bytes()))
prior=six.copy()
for k,d in prev.items():prior[k]=min(prior.get(k,24),d)
best={};sets=defaultdict(list);ws=defaultdict(list)
for m in masks:
    k=f"{m['slice']}/{m['sample']}";a=m['entrance'];d=bytes.fromhex(m['destination_body'])
    assert play(bytes(24)+src[k],a)[24:]==d
    hit=set()
    for idx,t in dest[d].items():
        # Reconstruct source by inverse transport and dual-replay the full composed word.
        x=play(cs[int(idx)]+d,undo(a));assert x[24:]==src[k]
        i=ids[x[:24]];hit.add(i)
        w=a+decode(t);check(x,w,23)
        key=k,i
        if key not in best or len(best[key])>len(w):best[key]=w
    assert sum(1<<i for i in hit).to_bytes(1440,'little').hex()==m['mask']
    sets[k].append(hit);ws[k].append(a)
print("body routes receipts best_pair union direct_six extra_vs_six extra_vs_earlier_panel")
rows=[]
for row in meta['rows']:
    k=f"{row['slice']}/{row['sample']}";s=sets[k]
    assert ws[k]==row['entrances'] and [len(h) for h in s]==row['success']
    a=max(len(v|w) for v,w in itertools.combinations(s,2))
    u=set.union(*s)
    assert 11520-len(u)==row['all_route_miss'] and 11520-a==row['best_pair']['both_miss']
    l=[len(s),sum(map(len,s)),a,len(u),sum(b==k for b,i in six),sum((k,i) not in six for i in u),sum((k,i) not in prior for i in u)]
    print(k,*l);rows.append(l)
print('total',*map(sum,zip(*rows)))
for cap in [21,22,23]:
    print('new at cap',cap,'relative to earlier union',sum(len(w)<=cap<prior.get(k,24) for k,w in best.items()))
out=''.join(f"{k}\t{i}\t"+''.join(format(m,'x') for m in w)+'\n' for (k,i),w in sorted(best.items()) if (k,i) not in prior)
(here/'new-pullbacks.tsv').write_text(out)
print('new-pullbacks.tsv SHA-256',hashlib.sha256(out.encode()).hexdigest())
better=''.join(f"{k}\t{i}\t"+''.join(format(m,'x') for m in w)+'\n' for (k,i),w in sorted(best.items()) if len(w)<prior.get((k,i),24))
(here/'improved-pullbacks.tsv').write_text(better)
print('Improved or new',len(better.splitlines()))
