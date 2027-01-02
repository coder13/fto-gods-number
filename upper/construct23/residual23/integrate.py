"""Compare panel certificates to existing indexed receipts on full states."""
import argparse
from pathlib import Path
import sys
from functools import lru_cache

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'upper/construct23'))
from short_receipts import play, frames
from model import corner_tree
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check

def main(write):
    top=HERE.parent
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').open()]
    corners=sorted(corner_tree())
    targets=dict(l.split() for l in (HERE/'targets.tsv').open())
    meta={a:(int(r),int(i)) for a,r,i in (l.split() for l in (HERE/'provenance.tsv').open())}
    words={}
    for file in ('direct-3s.tsv','direct-retry.tsv'):
        for l in (HERE/file).open():
            a,w=l.split()
            assert a not in words
            words[a]=w
    assert set(words)==set(targets)==set(meta)
    @lru_cache(None)
    def stabilizer(r):
        body=bytes.fromhex(rows[r][0])
        images=[(p,c) for p,c in ACTIONS if bytes(c[body[j-24]] for j in p[24:])==body]
        assert min(bytes(c[body[j-24]] for j in p[24:]) for p,c in ACTIONS)==body
        return images
    def canonical(r,s):
        body=bytes.fromhex(rows[r][0])
        assert s[24:]==body
        images=[transform(s,p,c) for p,c in stabilizer(r)]
        assert all(t[24:]==body for t in images)
        return min(images)
    relevant={r for r,i in meta.values()}
    seen=set()
    for file in [top/'wave_direct.tsv',top/'wave_gaps.tsv',top/'extend_gaps.tsv',
                 *(p for p in top.glob('*_hits.tsv') if p.name!='round47_hits.tsv')]:
        for l in file.open():
            r,i=map(int,l.split()[:2])
            if r in relevant:
                s=corners[i]+bytes.fromhex(rows[r][0])
                seen.add(canonical(r,s))
    out=[]; panel=set()
    for a,w in sorted(words.items()):
        r,i=meta[a];s=bytes.fromhex(targets[a])
        assert s==corners[i]+bytes.fromhex(rows[r][0]) and str(i) in rows[r][3:]
        key=canonical(r,s)
        assert key not in panel
        panel.add(key)
        word=tuple(int(c,16) for c in w)
        assert len(word)<=23 and play(s,word) in frames
        check(s,word)
        if key not in seen:
            out.append((r,i,w))
    text=''.join(f'{r}\t{i}\t{w}\n' for r,i,w in sorted(out))
    dest=top/'round47_hits.tsv'
    if write: dest.write_text(text)
    else: assert dest.read_text()==text
    print('panel full-state orbits',len(panel),'additional indexed receipts',len(out))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true')
    main(p.parse_args().write)
