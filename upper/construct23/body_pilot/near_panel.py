"""Freeze unresolved indexed representatives before a numbered wave."""
from pathlib import Path
from collections import defaultdict
import hashlib,json,re,sys
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree

def sha(b):return hashlib.sha256(b).hexdigest()
def main(out,round_no):
    out.mkdir(parents=True,exist_ok=False)
    index=ROOT/'lower/h200/results/global-return-gaps.tsv'
    rows=[l.split() for l in index.read_text().splitlines()]
    known=defaultdict(set)
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*TOP.glob('*_hits.tsv')]:
        m=re.fullmatch(r'round(\d+)_hits.tsv',f.name)
        if m and int(m[1])>=round_no:continue
        for l in f.read_text().splitlines():
            r,i=map(int,l.split()[:2]);known[r].add(i)
    corners=sorted(corner_tree());records=[];targets={}
    for r,row in enumerate(rows):
        pending=sorted(set(map(int,row[3:]))-known[r]);b=bytes.fromhex(row[0])
        if not pending:continue
        records.append(dict(row=r,body=b.hex(),pending=pending))
        for i in pending:
            s=corners[i]+b;k=sha(s);assert k not in targets;targets[k]=s.hex()
    raw=''.join(f'{k}\t{v}\n' for k,v in targets.items())
    (out/'targets.tsv').write_text(raw)
    (out/'plan.json').write_text(json.dumps(dict(round=round_no,index_sha256=sha(index.read_bytes()),
        targets_sha256=sha(raw.encode()),rows=records,
        selection='All remaining indexed representatives after earlier numbered waves.'),indent=2)+'\n')
    print(len(records),len(targets),sha(raw.encode()))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),int(sys.argv[2]))
