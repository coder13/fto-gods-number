"""Independently replay saved full-site witnesses and check scoped union masks."""
import argparse, csv, gzip, hashlib, json, sys, tarfile, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import producer as R
from extend23 import check

def audit(root):
    report=json.loads((root/'report.json').read_text())
    baseline_path=R.HERE.parent/'results/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz'
    with gzip.open(baseline_path,'rt') as f:
        base={bytes.fromhex(l.split('\t')[1]) for l in f}
    assert R.sha(baseline_path)==report['baseline_sha256']
    corners=sorted(R.CORNERS,key=R.CORNERS.get)
    seen=set(base); union=set(); rows=[]
    for pair in report['pairs']:
        d=root/'serial'/f'pair-{pair:02}'
        bodies=R.bodies(bytes.fromhex(R.PAIRS[pair][3]),20261231+pair)
        masks=[bytearray(4096*1440) for _ in range(2)]
        positions=set(); n=0
        with gzip.open(d/'verified.tsv.gz','rt') as f:
            for row in csv.DictReader(f,delimiter='\t'):
                b,c,j=map(int,(row['body'],row['corner'],row['bank']))
                x=bytes.fromhex(row['position'])
                assert x==corners[c]+bodies[b]
                moves=[int(m,16) for m in row['solution']]
                assert len(moves)==int(row['length'])<=23
                check(x,moves)
                assert x not in positions
                positions.add(x);masks[j][1440*b+c//8]|=1<<(c%8);n+=1
        for j,mask in enumerate(masks):
            assert mask==gzip.decompress((d/f'bank{j}.mask.gz').read_bytes())
            assert hashlib.sha256(mask).hexdigest()==report['modes']['serial']['pairs'][str(pair)]['mask_sha256'][j]
        fresh=len(positions-seen);seen.update(positions);union.update(positions)
        rows.append(dict(pair=pair,verified=n,raw_fresh=fresh))
    digest=hashlib.sha256(b''.join(sorted(union))).hexdigest()
    for mode in report['modes'].values():
        assert len(union)==mode['unique'] and digest==mode['union_sha256']
    return dict(scope='Full-site raw union against scoped body6576 baseline; no symmetry closure',
                rows=rows,unique=len(union),fresh=len(union-base),sha256=digest)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);a=p.parse_args()
    with tempfile.TemporaryDirectory() as d:
        with tarfile.open(a.archive) as t:
            t.extractall(d,filter='data')
        print(json.dumps(audit(Path(d)),indent=2))
