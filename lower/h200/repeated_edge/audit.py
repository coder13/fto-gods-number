"""Check exported masks and full-site union. Exact raw-site baseline scope is explicit."""
import argparse, csv, gzip, hashlib, json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import moves, frames, play, corner_tree

def main():
    p=argparse.ArgumentParser()
    p.add_argument('directory',type=Path)
    p.add_argument('--baseline',type=Path,required=True,help='gzip TSV with raw 60-site hex in column 2')
    args=p.parse_args()
    corners=sorted(corner_tree())
    goals=set(frames)
    with gzip.open(args.baseline,'rt') as f:
        baseline={bytes.fromhex(l.split('\t')[1]) for l in f}
    assert all(len(x)==60 for x in baseline)
    seen=set(baseline); reports=[]; total=Counter()
    for d in sorted(args.directory.glob('pair-*')):
        if not (d/'report.json').exists(): continue
        r=json.loads((d/'report.json').read_text())
        bodies=gzip.decompress((d/'bodies.bin.gz').read_bytes())
        assert len(bodies)==4096*36
        masks=[bytearray(4096*1440) for _ in range(2)]
        positions=[set(),set()]
        with gzip.open(d/'verified.tsv.gz','rt') as f:
            for row in csv.DictReader(f,delimiter='\t'):
                b,c,j=map(int,(row['body'],row['corner'],row['bank']))
                x=bytes.fromhex(row['position'])
                assert x==corners[c]+bodies[36*b:36*(b+1)]
                w=[int(m,16) for m in row['solution']]
                assert len(w)==int(row['length'])<=23 and play(x,w) in goals
                assert x not in positions[j]
                positions[j].add(x)
                masks[j][1440*b+c//8]|=1<<(c%8)
        for j,m in enumerate(masks):
            assert m==gzip.decompress((d/f'bank{j}.mask.gz').read_bytes())
            assert hashlib.sha256(m).hexdigest()==r['mask_sha256'][j]
        a,b=positions
        assert [len(a),len(b)]==r['bank'] and len(a&b)==r['overlap']
        union=a|b
        assert len(union)==r['union']
        forward=[len(a),len(b-a),0];reverse=[len(b),len(a-b),0]
        assert forward[0]+forward[1]==reverse[0]+reverse[1]==len(union)
        fresh=len(union-seen);overlap=len(union&seen);seen.update(union)
        total.update(raw_union=len(union),fresh=fresh,overlap=overlap)
        reports.append(dict(pair=r['pair'],edge=r['edge'],forward=forward,reverse=reverse,
                            fresh_raw=fresh,overlap_raw=overlap,seconds=r['seconds']))
    assert [r['pair'] for r in reports]==list(range(len(reports)))
    print(json.dumps(dict(scope='Exact 60-site keys only; no symmetry closure or global credit',
        baseline=str(args.baseline),baseline_count=len(baseline),pairs=reports,totals=total),indent=2))

if __name__=='__main__':main()
