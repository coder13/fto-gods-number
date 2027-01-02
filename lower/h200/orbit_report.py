"""Cross-check a completed Lean run against an independent count of corner orbits.

This does not invoke Lean. Run verify_orbit_feed.sh for fresh proof checking.
"""
from collections import Counter, defaultdict
from operator import itemgetter
from pathlib import Path
import argparse
import json

from model import group_actions, require
from orbit_check import assertions, inputs, sha, tsv
from orbit_plan_count import count


def inspect(feed, directory):
    plans, groups = inputs(feed, directory)
    census = count()
    entries = tsv(directory/'index.tsv')
    summary = json.loads((directory/'summary.json').read_text())
    checked = json.loads((directory/'checked.json').read_text())
    require(summary == dict(families=len(entries), plans=len(plans), groups=len(groups),
            representative_words=census['representative_words'],
            uncompressed_words=census['uncompressed_words'],
            families_per_plan=dict(Counter(e['plan'] for e in entries))), 'summary mismatch')
    # Recompute stabilizers from the actual 36 sites in the index, using the
    # independent action ordering of the counting code.
    maps = [(itemgetter(*(j-24 for j in p[24:])), c+bytes(196)) for p,c in group_actions()]
    expected = {tuple(r['action_indices']):r for r in census['plans']}
    seen = {}
    sizes = defaultdict(Counter)
    for row in entries:
        body = bytes.fromhex(row['body'])
        key = tuple(i for i,(pull,c) in enumerate(maps) if bytes(pull(body)).translate(c)==body)
        name = row['plan']
        require(seen.setdefault(name,key)==key and key in expected, 'mismatched stabilizer')
        n = expected[key]['representatives']
        require(n==int(row['representatives']), 'wrong number of representatives')
        require(row['base']==f"OrbitFeed.B{int(row['id']):04d}.base", 'base name mismatch')
        sizes[len(key)].update(families=1, representatives=n)
    require(len(seen)==len(expected) and set(seen.values())==set(expected), 'missing stabilizer')
    for name,key in seen.items():
        require(summary['families_per_plan'][name]==expected[key]['families'], 'multiplicity')
        sizes[len(key)]['plans'] += 1
    modules = []
    for name in sorted(plans + list(groups)):
        rows = groups.get(name,[])
        path = directory/(name.replace('.','/')+'.lean')
        source = path.read_bytes()
        log = path.with_suffix('.log').read_text()
        require('sorry' not in log and 'error:' not in log, 'unclean proof log')
        if rows:
            require(source.splitlines()[0]==('import '+rows[0]['plan']).encode() and
                    all(row['plan']==rows[0]['plan'] for row in rows), 'wrong plan import')
            for row in rows:
                line = f"'{row['theorem']}' depends on axioms: [propext, Classical.choice, Quot.sound]"
                require(log.splitlines().count(line)==1, 'missing axiom report')
        modules.append(dict(module=name, source=sha(source), families=len(rows),
                       assertions=sha(assertions(rows)) if rows else None,
                       words=sum(int(e['representatives']) for e in rows)))
    require(checked == dict(families=len(entries), plans=len(plans), groups=len(groups),
            representatives=census['representative_words'], feed_sha256=sha(feed.read_bytes()),
            index_sha256=sha((directory/'index.tsv').read_bytes()), modules=modules), 'receipt mismatch')
    return dict(by_stabilizer_order={str(k):dict(sizes[k]) for k in sorted(sizes)},
                families=len(entries), representatives=census['representative_words'],
                uncompressed_words=census['uncompressed_words'],
                body_assertions_sha256=sha(assertions(entries)))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('feed',type=Path)
    p.add_argument('directory',type=Path)
    p.add_argument('--reference',type=Path,help='compare semantic report with archived run')
    args = p.parse_args()
    report = inspect(args.feed,args.directory)
    if args.reference:
        require(report==json.loads(args.reference.read_text()), 'archived report mismatch')
    print(json.dumps(report,indent=2))
