"""Reconcile frozen body-6576 witnesses and emit only new Lean bounds."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path

from extend23 import check
from global_checker_body_trial_lean import render
from global_checker_region_ingest import Region
from model import require

ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'lower/h200/results/global-checker-target-ownership-v1'
F=ROOT/'lower/h200/results/family-wave'
SOURCES=[
    (D/'body6576-splice-union','witnesses.tsv.gz','union_sha256'),
    (D/'body6576-bridge','witnesses.tsv.gz','witness_sha256'),
    (F/'body-join-overlap-v1','snapshot.tsv.gz','snapshot_sha256'),
    (F/'body-join4-v1','witnesses.tsv.gz','witness_sha256'),
    (F/'body-join5-v1','witnesses.tsv.gz','witness_sha256'),
]

def sha(b):return sha256(b).hexdigest()
def encode(w):return ''.join(format(m,'x') for m in w)
def rows_bytes(rows):
    return ''.join(f'{k}\t{s.hex()}\t{encode(w)}\n' for k,(s,w) in sorted(rows.items())).encode()

def reconcile():
    region=Region(D/'independent-region')
    body=region.bodies[6576]
    combined={};new={};provenance=[];reports=[]
    for i,(folder,filename,digest_key) in enumerate(SOURCES):
        report=json.loads((folder/'report.json').read_text())
        raw=gzip.decompress((folder/filename).read_bytes())
        require(sha(raw)==report[digest_key],'frozen input digest')
        local=set();fresh=0;improved=0
        for line in raw.decode().splitlines():
            k,x,v=line.split();s=bytes.fromhex(x);w=tuple(int(c,16) for c in v)
            require(sha(s)==k and k not in local and s[24:]==body,'target identity')
            bi,ci=region.locate(s)
            require(bi==6576 and 0<=ci<11520,'owned coordinate')
            check(s,w);local.add(k)
            if k not in combined:
                combined[k]=(s,w);fresh+=1
                if i>=2:new[k]=(s,w)
                provenance.append((k,i,ci))
            elif (len(w),w)<(len(combined[k][1]),combined[k][1]):
                improved+=1
        reports.append(dict(source=str(folder.relative_to(ROOT)),sha256=sha(raw),
                            rows=len(local),fresh=fresh,shorter_alternatives=improved))
    require(len(combined)<=11520,'body capacity')
    return combined,new,provenance,reports

def generate(out):
    require(not out.exists(),'fresh output')
    all_rows,new,prov,reports=reconcile()
    out.mkdir(parents=True)
    data=rows_bytes(all_rows);additional=rows_bytes(new)
    p=''.join(f'{k}\t{i}\t{c}\n' for k,i,c in sorted(prov)).encode()
    for name,b in [('union.tsv.gz',data),('additional.tsv.gz',additional),('provenance.tsv.gz',p)]:
        (out/name).write_bytes(gzip.compress(b,mtime=0))
    lean=render(new,'Body6576Refresh')
    (out/'Body6576Refresh.lean').write_text(lean)
    report=dict(body=6576,capacity=11520,verified=len(all_rows),unknown=11520-len(all_rows),
                prior=2265,additional=len(new),sources=reports,
                sha256=dict(union=sha(data),additional=sha(additional),
                            provenance=sha(p),lean=sha(lean.encode())),
                scope='Frozen raw owned body only. Dual replay and exact key union. '
                      'Lean source certifies the additional rows; source-to-literal '
                      'linkage is checked by regeneration. No global union claim.')
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

def verify(out,lean_path):
    all_rows,new,prov,reports=reconcile()
    report=json.loads((out/'report.json').read_text())
    require(report['sources']==reports and report['verified']==len(all_rows) and
            report['additional']==len(new) and report['unknown']==11520-len(all_rows),'report')
    p=''.join(f'{k}\t{i}\t{c}\n' for k,i,c in sorted(prov)).encode()
    for name,b in [('union',rows_bytes(all_rows)),('additional',rows_bytes(new)),('provenance',p)]:
        require(gzip.decompress((out/(name+'.tsv.gz')).read_bytes())==b and
                sha(b)==report['sha256'][name],'union output')
    src=render(new,'Body6576Refresh')
    require(lean_path.read_text()==src and sha(src.encode())==report['sha256']['lean'],'Lean source')
    return dict(verified=len(all_rows),additional=len(new),unknown=11520-len(all_rows))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path);p.add_argument('--verify-lean',type=Path)
    a=p.parse_args()
    print(json.dumps(verify(a.output,a.verify_lean) if a.verify_lean else generate(a.output),indent=2))
