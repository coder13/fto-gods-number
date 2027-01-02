"""Freeze append-only body trial outputs and validate their target-owned witnesses."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import json
from pathlib import Path

from extend23 import check
from global_checker_region_ingest import Region, NC
from model import require


def digest(data):
    return sha256(data).hexdigest()


def freeze(source, out, body):
    require(not out.exists(), 'fresh snapshot required')
    out.mkdir(parents=True)
    files = {}
    for name in ('targets.tsv','reused.tsv','words.tsv','retry15.tsv','retry90.tsv'):
        p = source/name
        if not p.exists():
            require(name not in ('targets.tsv','reused.tsv','words.tsv'), 'missing input')
            continue
        raw = p.read_bytes()
        # The producer may be appending a row. Never include a partial row.
        end = raw.rfind(b'\n')+1
        data = raw[:end]
        if name == 'targets.tsv':
            require(end==len(raw) and p.read_bytes()==raw, 'unstable target list')
        (out/(name+'.gz')).write_bytes(gzip.compress(data,mtime=0))
        files[name] = dict(sha256=digest(data),bytes=len(data),rows=data.count(b'\n'))
    meta=dict(body=body,created_utc=datetime.now(timezone.utc).isoformat(),
              source=str(source),files=files,
              scope='Complete rows from each file; files need not be simultaneous.')
    (out/'snapshot.json').write_text(json.dumps(meta,indent=2)+'\n')


def validate(region, folder):
    meta=json.loads((folder/'snapshot.json').read_text())
    b=meta['body']
    require(0<=b<len(region.bodies), 'body index')
    body=region.bodies[b]
    inputs={}
    for name,info in meta['files'].items():
        require(name in ('targets.tsv','reused.tsv','words.tsv','retry15.tsv','retry90.tsv'),
                'unexpected source')
        data=gzip.decompress((folder/(name+'.gz')).read_bytes())
        require(digest(data)==info['sha256'] and len(data)==info['bytes'] and
                data.count(b'\n')==info['rows'], 'snapshot digest')
        inputs[name]=data.decode().splitlines()
    targets={}
    for line in inputs['targets.tsv']:
        key,raw=line.split('\t');state=bytes.fromhex(raw)
        require(key==digest(state) and key not in targets and len(state)==60 and
                state[24:]==body, 'target ownership')
        bi,ci=region.locate(state)
        require(bi==b and ci not in targets.values(), 'target coordinate')
        targets[key]=ci
    require(len(targets)==NC and set(targets.values())==set(range(NC)), 'target completeness')
    best={};events=[]
    for name in sorted(inputs):
        if name=='targets.tsv': continue
        new=dups=0
        for line in inputs[name]:
            key,word=line.split('\t')
            require(key in targets and len(word)<=23 and
                    all(c in '0123456789abcdef' for c in word), 'witness syntax')
            ci=targets[key];state=region.corners[ci]+body
            check(state,tuple(int(c,16) for c in word))
            if ci in best:
                dups+=1
                best[ci]=min(best[ci],(len(word),word,name))
            else:
                new+=1;best[ci]=(len(word),word,name)
        events.append(dict(source=name,new=new,duplicates=dups))
    lines=[]
    for ci,(_,word,_) in sorted(best.items()):
        state=region.corners[ci]+body
        lines.append('\t'.join((digest(state),state.hex(),word))+'\n')
    data=''.join(lines).encode()
    report=dict(body=b,body_hex=body.hex(),targets=NC,verified=len(best),
                unknown=NC-len(best),complete=len(best)==NC,
                lengths=dict(sorted(Counter(v[0] for v in best.values()).items())),
                events=events,witness_sha256=digest(data),
                scope='Positive native and sticker replays only; no exclusion or Lean claim.')
    return data,report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='action',required=True)
    f=sub.add_parser('freeze');f.add_argument('source',type=Path);f.add_argument('out',type=Path)
    f.add_argument('--body',type=int,required=True)
    v=sub.add_parser('verify');v.add_argument('region',type=Path);v.add_argument('snapshot',type=Path)
    v.add_argument('--write',action='store_true')
    a=p.parse_args()
    if a.action=='freeze':
        freeze(a.source,a.out,a.body)
    else:
        data,report=validate(Region(a.region),a.snapshot)
        if a.write:
            for name,content in [('witnesses.tsv.gz',gzip.compress(data,mtime=0)),
                                 ('verification.json',(json.dumps(report,indent=2)+'\n').encode())]:
                with (a.snapshot/name).open('xb') as f:f.write(content)
        print(json.dumps(report,indent=2))


if __name__=='__main__':main()
