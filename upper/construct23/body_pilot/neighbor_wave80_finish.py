"""Combine pooled transfer and direct repairs into a full family ledger."""
import argparse,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;TOP=HERE.parent;ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from run import fmt
from extend23 import check
P=HERE/'neighbor-wave80'
def sha(b):return hashlib.sha256(b).hexdigest()
def main(work):
    b=bytes.fromhex(json.loads((P/'selection.json').read_text())['selected_body'])
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    assert bytes.fromhex(rows[431][0])==b
    corners=sorted(corner_tree());words={}
    for l in (P/'transferred.tsv').read_text().splitlines():
        i,w=l.split();i=int(i);assert i not in words
        words[i]=tuple(int(c,16) for c in w) if w!='-' else ()
    targets=dict(l.split() for l in (P/'targets.tsv').read_text().splitlines())
    missing={sha(corners[int(i)]+b):int(i) for i in (P/'missing.ids').read_text().splitlines()}
    assert targets.keys()==missing.keys()
    for name in ('direct-3s.tsv','direct-15s.tsv','direct-90s.tsv','direct-300s.tsv'):
        if not (P/name).exists():continue
        for l in (P/name).read_text().splitlines():
            k,w=l.split();i=missing[k];assert i not in words and sha(bytes.fromhex(targets[k]))==k
            words[i]=tuple(int(c,16) for c in w)
    assert set(words)==set(range(11520))
    for i,w in words.items():
        assert len(w)<=23 and play(corners[i]+b,w) in frames
        check(corners[i]+b,w)
    raw=('FTO1 '+b.hex()+'\n'+''.join(fmt(words[i])+'\n' for i in range(11520))).encode()
    work.mkdir(parents=True,exist_ok=False);(work/(b.hex()+'.txt')).write_bytes(raw)
    known=set()
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*TOP.glob('*_hits.tsv')]:
        if f.name=='round80_hits.tsv':continue
        for l in f.open():
            r,i=map(int,l.split()[:2])
            if r==431:known.add(i)
    gaps=set(map(int,rows[431][3:]));new=sorted(gaps-known)
    (TOP/'round80_hits.tsv').write_text(''.join(f'431\t{i}\t'+''.join(format(m,'x') for m in words[i])+'\n' for i in new))
    (P/'audit.json').write_text(json.dumps(dict(row=431,ledger_sha256=sha(raw),transferred=11508,
        direct=12,indexed_gaps=len(gaps),new_indexed=len(new),prior_indexed=len(gaps)-len(new),
        scope='Full fixed-body ledger, with indexed overlap removed. Other partial coverage may exist.'),indent=2)+'\n')
    print('verified full ledger',len(words),'new indexed',len(new))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('work',type=Path);a=p.parse_args();main(a.work.resolve())
