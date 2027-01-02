"""Screen two-turn entrances with exact prefix rewrites on archived bodies.

Only source words of length 22 or 23 need a rewrite. Prefixes up to three
source moves are replaced by a shortest full-site permutation word. A
successful screen is conditional until the transported words are replayed.
"""
import gzip,hashlib,json,sys,time
from pathlib import Path
from collections import defaultdict
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from model import identity,play
from neighbor_transfer import ball,body_image
from neighbor_seeds import ACTIONS
from finalize import body_actions

def sha(b):return hashlib.sha256(b).hexdigest()
def replacement(paths,entrance,w):
    # entrance is the forward setup; invert in reverse order.
    back=tuple(m^8 for m in reversed(entrance))
    for k in range(min(3,len(w))+1):
        v=paths.get(play(identity,back+w[:k]))
        if v is not None and len(v)+len(w)-k<=23:return v+w[k:]
    return None

def main(max_missing=0):
    tick=time.monotonic()
    mf=HERE.parent/'residual23/local-bundle-manifest.json'
    bank=json.loads(mf.read_text())
    excluded={body_actions(bytes.fromhex(r['body']))[0] for r in bank.values()}
    folders=[HERE/'multi-parent-run',HERE/'heldout204',HERE/'neighbor6576-prefix5']+[HERE/f'neighbor-rank{i}' for i in (1,2,3)]+list((HERE/'closure-six').glob('[0-5]'))
    for p in folders:
        excluded.add(body_actions(bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body']))[0])
    paths=ball(4)
    pairs=[(a,b) for a in range(16) for b in range(16) if a%8!=b%8]
    candidates=defaultdict(list);success=0;tested=0
    for row,rec in bank.items():
        body=bytes.fromhex(rec['body'])
        raw=gzip.decompress((HERE.parent/'families/bundle'/f'{row}.txt.gz').read_bytes())
        assert sha(raw)==rec['ledger_sha256']
        lines=raw.decode().splitlines()
        assert lines[0]==f'FTO1 {body.hex()}' and len(lines)==11521
        # Longest first, so failed entrances are usually rejected early.
        from collections import Counter
        freq=Counter(tuple(int(c,16) for c in w) for w in lines[1:] if w!='-' and len(w)>=22)
        words=sorted(freq,key=lambda w:(-len(w),w))
        for pair in pairs:
            tested+=1
            missing=0
            for w in words:
                if replacement(paths,pair,w) is None:
                    missing+=freq[w]
                    if missing>max_missing:break
            if missing>max_missing:continue
            success+=1
            t=play(bytes(24)+body,pair)[24:]
            key=min(body_image(t,p,c) for p,c in ACTIONS)
            if key not in excluded:candidates[key].append((row,pair,missing))
    result=dict(manifest_sha256=sha(mf.read_bytes()),parents=len(bank),
      max_missing=max_missing,prefix_depth=3,ball_depth=4,ball_states=len(paths),tested_parent_pairs=tested,
      successful_parent_pairs=success,new_candidate_body_orbits=len(candidates),
      candidates=[dict(body=b.hex(),sources=candidates[b]) for b in sorted(candidates)],
      seconds=round(time.monotonic()-tick,3),
      scope='Conditional full-body screen with exact short prefix actions. No new proof credit.')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--max-missing',type=int,default=0)
    a=p.parse_args();assert a.max_missing>=0;main(a.max_missing)
