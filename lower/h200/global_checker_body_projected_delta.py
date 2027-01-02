"""Merge the frozen projected-join positives into the body-6576 ledger."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path

from extend23 import check
from global_checker_body_trial_lean import render
from global_checker_body_union_refresh import D, F, encode, rows_bytes, sha
from global_checker_region_ingest import Region
from model import require

def inputs():
    old=D/'body6576-refresh';projected=F/'body-projected-join-v1'
    region=Region(D/'independent-region')
    result={};extra={};reports=[]
    for folder,file,field in [(old,'union.tsv.gz','union'),
                              (projected,'witnesses.tsv.gz','witnesses_sha256')]:
        meta=json.loads((folder/'report.json').read_text())
        expected=meta['sha256'][field] if folder==old else meta[field]
        raw=gzip.decompress((folder/file).read_bytes())
        require(sha(raw)==expected,'input digest')
        local=set();fresh=0
        for line in raw.decode().splitlines():
            fields=line.split();require(len(fields)==(3 if folder==old else 6),'row format')
            k,x,v=fields[:3];s=bytes.fromhex(x);w=tuple(int(c,16) for c in v)
            require(sha(s)==k and k not in local and region.locate(s)[0]==6576,'target')
            check(s,w);local.add(k)
            if k not in result:
                result[k]=(s,w);fresh+=1
                if folder==projected:extra[k]=(s,w)
        reports.append(dict(source=folder.name,sha256=expected,rows=len(local),fresh=fresh))
    return result,extra,reports

def generate(out):
    require(not out.exists(),'fresh output')
    union,extra,reports=inputs()
    out.mkdir(parents=True)
    for name,rows in [('union',union),('additional',extra)]:
        (out/(name+'.tsv.gz')).write_bytes(gzip.compress(rows_bytes(rows),mtime=0))
    src=render(extra,'Body6576Projected')
    (out/'Body6576Projected.lean').write_text(src)
    report=dict(body=6576,verified=len(union),unknown=11520-len(union),
                additional=len(extra),sources=reports,
                sha256=dict(union=sha(rows_bytes(union)),additional=sha(rows_bytes(extra)),
                            lean=sha(src.encode())),
                scope='Exact raw body union; projected positives only, no global coverage claim.')
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

def verify(out,lean):
    union,extra,reports=inputs()
    meta=json.loads((out/'report.json').read_text())
    require(meta['sources']==reports and meta['verified']==len(union) and
            meta['additional']==len(extra) and meta['unknown']==11520-len(union),'counts')
    for name,rows in [('union',union),('additional',extra)]:
        raw=rows_bytes(rows)
        require(gzip.decompress((out/(name+'.tsv.gz')).read_bytes())==raw and
                sha(raw)==meta['sha256'][name],'output')
    src=render(extra,'Body6576Projected')
    require(lean.read_text()==src and sha(src.encode())==meta['sha256']['lean'],'Lean')
    return dict(verified=len(union),additional=len(extra),unknown=11520-len(union))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    p.add_argument('--verify-lean',type=Path);a=p.parse_args()
    print(json.dumps(verify(a.output,a.verify_lean) if a.verify_lean else generate(a.output),indent=2))
