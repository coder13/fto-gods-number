"""Check the incremental splice bank and count indexed family closures."""
import argparse,gzip,hashlib,json,sys,re
from collections import defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent;TOP=HERE.parent;ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from finalize import canonical,body_actions
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check
def sha(b):return hashlib.sha256(b).hexdigest()
def main(round_no):
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    corners=sorted(corner_tree());prior=defaultdict(set);new={}
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*TOP.glob('*_hits.tsv')]:
        match=re.fullmatch(r'round(\d+)_hits.tsv',f.name)
        if match and int(match[1])>round_no:continue
        for l in f.open():
            r,i,w=l.split();r,i=int(r),int(i)
            assert i in map(int,rows[r][3:])
            if f.name==f'round{round_no}_hits.tsv':
                assert (r,i) not in new;new[r,i]=w
            else:prior[r].add(i)
    assert all(i not in prior[r] for r,i in new)
    residual=TOP/'residual23'
    local={bytes.fromhex(l) for l in gzip.decompress((residual/'local-indexed.tsv.gz').read_bytes()).decode().splitlines()}
    panels={canonical(bytes.fromhex(l.split()[1])) for n in ('targets.tsv','fresh/targets.tsv','independent/targets.tsv')
            for l in (residual/n).read_text().splitlines()}
    glob=set(json.loads(gzip.decompress((residual/'fresh/target11-manifest.json.gz').read_bytes()))['universe'])
    complete=set()
    for f in (ROOT/'lower/h200/results/global-return-completed.tsv',
              ROOT/'lower/h200/results/family-wave/seams-additional.txt'):
        complete.update(body_actions(bytes.fromhex(l.split()[0]))[0] for l in f.read_text().splitlines())
    bundle=json.loads((residual/'local-bundle-manifest.json').read_text())
    complete.update(body_actions(bytes.fromhex(v['body']))[0] for v in bundle.values())
    keys=set();weights=0
    for (r,i),w in sorted(new.items()):
        b=bytes.fromhex(rows[r][0]);assert body_actions(b)[0] not in complete
        s=corners[i]+b;v=tuple(int(c,16) for c in w)
        assert len(v)<=23 and play(s,v) in frames
        check(s,v);k=canonical(s);assert k not in keys;keys.add(k)
        weights+=len({transform(s,p,c)[:24] for p,c in ACTIONS
                      if bytes(c[b[j-24]] for j in p[24:])==b})
    touched={r for r,i in new}
    closed=sorted(r for r in touched if set(map(int,rows[r][3:]))==prior[r]|{i for rr,i in new if rr==r})
    result=dict(new_indexed=len(keys),new_fixed_body_oriented=weights,touched_rows=len(touched),
        new_closed_rows=closed,frozen_local_overlap=len(keys&local),frozen_panel_overlap=len(keys&panels),
        frozen_global_overlap=sum(sha(k) in glob for k in keys),complete_body_overlap=0,
        scope='Full-state dedup against pinned local, panel and Global inventories. Other live methods excluded. Closures refer to indexed gaps.')
    (HERE/f'near-splice{round_no}-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('round',type=int);a=p.parse_args();main(a.round)
