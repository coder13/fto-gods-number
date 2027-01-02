"""Bounded target-owned union of exact short offers, including expensive single offers.

The frozen screen defines the target bodies before inspecting extra offers.
The output uses the materialize_two_entry screen format. This is positive-only.
"""
import argparse
from collections import defaultdict, Counter
from functools import lru_cache
import json
from pathlib import Path
import time
from pooled_two_entry import load, sha
from neighbor_seeds import ACTIONS
from neighbor_transfer import ball, body_image
from two_entry_screen import replacement
from extend_gaps import transform
from model import corner_tree, play


def main(old_path, output, count, depth=2):
    tick = time.monotonic()
    old = json.loads(old_path.read_text())
    sources = load(old['stage'])
    assert {r: v[2] for r, v in sources.items()} == old['source_hashes']
    # Predeclare the closest frozen candidates. Existing pooled offers are the baseline.
    selected = old['reports'][:count]
    images = defaultdict(list)
    action_lookup = {(p,c): i for i,(p,c) in enumerate(ACTIONS)}
    for n, report in enumerate(selected):
        target = bytes.fromhex(report['body'])
        for p,c in ACTIONS:
            ip = bytes(p.index(j) for j in range(60))
            ic = bytes(c.index(j) for j in range(60))
            act = action_lookup[(ip,ic)]
            images[body_image(target,p,c)].append((n,act))
    corners = sorted(corner_tree())
    ci = {c:i for i,c in enumerate(corners)}
    paths = ball(4)
    @lru_cache(maxsize=200000)
    def affordable(q,w):
        return len(w)+len(q)<=23 or replacement(paths,q,w) is not None
    pairs = [(a,b) for a in range(16) for b in range(16) if a%8!=b%8]
    if depth == 3:
        pairs += [(a,b,c) for a,b in pairs for c in range(16) if b%8!=c%8]
    assert depth in (2,3)
    offers = defaultdict(list)
    matched = 0
    for row,(body,words,_) in sources.items():
        for q in pairs:
            moved = play(bytes(24)+body,q)[24:]
            matches = images.get(moved)
            if not matches: continue
            matched += len(matches)
            bad = [i for i,w in enumerate(words) if not affordable(q,w)]
            for n,act in matches:
                p,c = ACTIONS[act]
                target = bytes.fromhex(selected[n]['body'])
                assert body_image(moved,p,c)==target
                missing = frozenset(ci[transform(play(corners[i]+body,q),p,c)[:24]] for i in bad)
                assert len(missing)==len(bad)
                offers[n].append((missing,row,q,act))
    reports=[]
    for n,base in enumerate(selected):
        residual=set(base['missing_indices'])
        used=list(base['sources'])
        options=sorted(offers[n],key=lambda x:(len(x[0]),x[1],x[2],x[3]))
        while residual and options:
            o=min(options,key=lambda x:len(residual & x[0]))
            nxt=residual & o[0]
            if len(nxt)==len(residual):break
            residual=nxt
            used.append((o[1],o[2],o[3]))
        report=dict(base,union_missing=len(residual),missing_indices=sorted(residual),sources=used)
        reports.append(report)
    reports.sort(key=lambda r:(r['union_missing'],r['body']))
    result=dict(old, reports=reports, candidates=len(reports),
                complete_candidates=sum(not r['union_missing'] for r in reports),
                incremental_from=str(old_path), seconds=round(time.monotonic()-tick,3),
                targeted_matched_offers=matched, target_count=count, entrance_depth=depth,
                scope='Selected frozen bodies only. All normalized offers up to the chosen depth tested without individual hole cutoff. Unknown is not distance >23.')
    output.mkdir(parents=True,exist_ok=False)
    (output/'screen.json').write_text(json.dumps(result,indent=2)+'\n')
    print('targets',len(selected),'matched',matched,'improved',sum(r['union_missing']<next(x['union_missing'] for x in selected if x['body']==r['body']) for r in reports),
          'remaining',[r['union_missing'] for r in reports], 'seconds',result['seconds'])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('screen',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--count',type=int,default=12)
    p.add_argument('--depth',type=int,choices=(2,3),default=2)
    a=p.parse_args()
    main(a.screen.resolve(),a.output.resolve(),a.count,a.depth)
