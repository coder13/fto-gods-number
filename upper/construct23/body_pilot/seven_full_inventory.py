"""Check the seven scheduled body IDs against the full 2,541-body manifest."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from finalize import body_actions

def main():
    manifest=ROOT/'lower/h200/results/global-return-completed.tsv'
    raw=manifest.read_bytes()
    rows=raw.decode().splitlines()
    assert len(rows)==2541
    index={}
    for i,line in enumerate(rows):
        b,number,kind=line.split()
        key=body_actions(bytes.fromhex(b))[0]
        assert key not in index
        index[key]=dict(row_zero_based=i,body=b,number=int(number),kind=kind)
    report_path=ROOT/'lower/h200/results/global-checker-seven-v1/report.json'
    report=json.loads(report_path.read_text())
    results=[]
    for r in report['reports']:
        key=body_actions(bytes.fromhex(r['canonical_body']))[0]
        match=index.get(key)
        results.append(dict(id=r['body'],canonical_body=key.hex(),match=match,
            scheduled_keys=r['keys'],net_new_keys=0 if match else r['keys']))
    result=dict(manifest=str(manifest.relative_to(ROOT)),sha256=hashlib.sha256(raw).hexdigest(),
        schedule_report=str(report_path.relative_to(ROOT)),matches=sum(r['match'] is not None for r in results),
        bodies=len(results),net_new_keys=sum(r['net_new_keys'] for r in results),results=results,
        scope='Full-body overlap only, assuming the completed-body inventory. Alternate Lean certificates remain valid.')
    (HERE/'seven-full-inventory.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
