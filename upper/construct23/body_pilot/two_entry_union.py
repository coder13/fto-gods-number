"""Intersect the residual corners of near-complete two-entry offers."""
import gzip,hashlib,json,sys,time
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import corner_tree,identity,play
from neighbor_transfer import ball,body_image
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from two_entry_screen import replacement

def main():
    tick=time.monotonic()
    screen=json.loads((HERE/'two-entry-near-screen.json').read_text())
    bank=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    paths=ball(4);cache={};reports=[]
    for candidate in screen['candidates']:
        target=bytes.fromhex(candidate['body']);offers=[]
        for row,pair,reported in candidate['sources']:
            pair=tuple(pair)
            if row not in cache:
                raw=gzip.decompress((HERE.parent/'families/bundle'/f'{row}.txt.gz').read_bytes())
                assert hashlib.sha256(raw).hexdigest()==bank[row]['ledger_sha256']
                lines=raw.decode().splitlines()
                cache[row]=(bytes.fromhex(bank[row]['body']),
                    [tuple(int(c,16) for c in w) if w!='-' else () for w in lines[1:]])
            body,words=cache[row]
            missing=[i for i,w in enumerate(words) if len(w)>21 and replacement(paths,pair,w) is None]
            assert len(missing)==reported
            moved=play(bytes(24)+body,pair)[24:]
            maps=[(a,p,c) for a,(p,c) in enumerate(ACTIONS) if body_image(moved,p,c)==target]
            assert maps
            for a,p,c in maps:
                absent=frozenset(ci[transform(play(corners[i]+body,pair),p,c)[:24]] for i in missing)
                assert len(absent)==len(missing)
                offers.append((absent,row,pair,a))
        offers.sort(key=lambda o:(len(o[0]),int(o[1]),o[2],o[3]))
        residual=set(range(11520));used=[]
        while True:
            best=min(offers,key=lambda o:len(residual&o[0]))
            new=residual&best[0]
            if len(new)==len(residual):break
            residual=new;used.append((best[1],best[2],best[3]))
            if not residual:break
        reports.append(dict(body=candidate['body'],source_pairs=len(candidate['sources']),
            oriented_offers=len(offers),best_single_missing=len(offers[0][0]),
            union_missing=len(residual),greedy_sources=used,missing_indices=sorted(residual)))
    result=dict(candidates=len(reports),complete_candidates=sum(r['union_missing']==0 for r in reports),
        reports=reports,seconds=round(time.monotonic()-tick,3),
        scope='Conditional exact oriented union of screened offers only; no Lean credit.')
    (HERE/'two-entry-union.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='reports'},indent=2))
if __name__=='__main__':main()
