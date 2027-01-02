"""Screen archived bodies for universal one-turn transfer without prefix search.

A successful source/move pair covers every corner because the corner action
and goal-preserving symmetry are bijections. Candidates still require replay
and a packed Lean certificate before receiving proof credit.
"""
import gzip,hashlib,json,sys,time
from pathlib import Path
from collections import Counter,defaultdict
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from model import play,corner_tree
from neighbor_transfer import simplify_any,body_image
from neighbor_seeds import ACTIONS
from finalize import body_actions

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    start=time.monotonic()
    manifest=HERE.parent/'residual23/local-bundle-manifest.json'
    bank=json.loads(manifest.read_text())
    excluded={body_actions(bytes.fromhex(r['body']))[0] for r in bank.values()}
    for p in [HERE/'multi-parent-run',HERE/'heldout204',HERE/'neighbor6576-prefix5']+[HERE/f'neighbor-rank{i}' for i in (1,2,3)]:
        excluded.add(body_actions(bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body']))[0])
    complete=defaultdict(list);hist=Counter();fail_hist=Counter()
    for row,rec in bank.items():
        body=bytes.fromhex(rec['body'])
        raw=gzip.decompress((HERE.parent/'families/bundle'/f'{row}.txt.gz').read_bytes())
        assert sha(raw)==rec['ledger_sha256']
        lines=raw.decode().splitlines()
        assert lines[0]==f'FTO1 {body.hex()}' and len(lines)==11521
        # A <=22 word always accepts one extra turn.
        long=[tuple(int(c,16) for c in w) for w in lines[1:] if w!='-' and len(w)==23]
        for m in range(16):
            missing=sum(simplify_any(m,w) is None for w in long)
            fail_hist[missing]+=1
            if missing:continue
            hist['successful_parent_moves']+=1
            t=play(bytes(24)+body,(m,))[24:]
            key=min(body_image(t,p,c) for p,c in ACTIONS)
            if key not in excluded:complete[key].append((row,m))
    selected=min(complete,key=lambda b:sha(b'one-turn-closure-v1:'+b)) if complete else None
    result=dict(manifest_sha256=sha(manifest.read_bytes()),parents=len(bank),
        successful_parent_moves=hist['successful_parent_moves'],
        new_candidate_body_orbits=len(complete),potential_corner_rows=11520*len(complete),
        candidates=[dict(body=b.hex(),sources=complete[b]) for b in sorted(complete)],
        selected_body=selected.hex() if selected else None,
        selected_sources=complete.get(selected,[]),
        failed_corner_count_histogram=dict(sorted(fail_hist.items())),
        seconds=round(time.monotonic()-start,3),
        scope='Conditional candidates only. No target words generated or Lean proof credit in this screen.')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
