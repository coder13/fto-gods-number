"""Bounded native edge-projection search and audit for MixedSliceTranslations.

The prefix is frozen to the literal slice-6 control. Only suffixes of length
at most five preserving the twelve selected colors are retained. Distinct
edge orbits are a conservative separation test. This is native evidence
about paired images, independent of the Lean fixed-frame proof.
"""
import collections
import hashlib
import itertools
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'lower/h200'))
from model import play, group_actions

SAMPLE = int('2a2a2b2b2b282424242a28282727272525252626262929291d191a1f18231b22211c1e20060003050605070201070503020701040401030004000602', 16).to_bytes(60, 'little')
SLOTS = (45,46,47,48,49,50,54,55,56,57,58,59)
B = (3,4,7,6,11,12,15,14)

def edge_image(s, p, c):
    return bytes(c[s[p[i]]] for i in range(24, 36))

def main():
    s = SAMPLE
    rows = {s[24:36]: s}
    queue = collections.deque([s])
    while queue:
        t = queue.popleft()
        for m in B:
            u = play(t, [m])
            key = u[24:36]
            if key not in rows:
                rows[key] = u
                queue.append(u)
    assert len(rows) == 81
    group = group_actions()
    used = {edge_image(t,p,c) for t in rows.values() for p,c in group}
    assert len(used) == 81 * 576
    selected = []
    histogram = []
    for depth in range(1,6):
        candidates = {}
        for w in itertools.product(range(16), repeat=depth):
            if any((a ^ 8) == b for a,b in zip(w,w[1:])):
                continue
            t = play(s,w)
            if any(t[i] != s[i] for i in SLOTS):
                continue
            candidates.setdefault(t[24:36], w)
        added = 0
        for key,w in candidates.items():
            if key in used:
                continue
            t = play(s,w)
            orbit = {edge_image(t,p,c) for p,c in group}
            if used & orbit:
                continue
            assert len(orbit) == 576
            used.update(orbit)
            selected.append({'word':list(w),
                'code':sum(x << (6*j) for j,x in enumerate(key))})
            added += 1
        histogram.append([depth,len(candidates),added])
    assert len(selected) == 40
    # Reuse the short selected words as parents. The intermediate state
    # need not be in the slice. The final state must pass the same test.
    parents = [[]] + [x['word'] for x in selected]
    def extend(parents, max_extra, exact=False):
        candidates = {}
        for word in parents:
            t = play(s, word)
            room = min(max_extra, 7-len(word))
            lengths = [room] if exact and room > 0 else range(1, room+1)
            for n in lengths:
                for tail in itertools.product(range(16), repeat=n):
                    w = word + list(tail)
                    if any((a ^ 8) == b for a,b in zip(w,w[1:])):
                        continue
                    u = play(t,tail)
                    if any(u[i] != s[i] for i in SLOTS):
                        continue
                    key = u[24:36]
                    if key in used:
                        continue
                    if key not in candidates or (len(w),w) < (len(candidates[key]),candidates[key]):
                        candidates[key] = w
        added = []
        for key,w in sorted(candidates.items(), key=lambda kv:(len(kv[1]),kv[1])):
            if key in used:
                continue
            u = play(s,w)
            orbit = {edge_image(u,p,c) for p,c in group}
            if used & orbit:
                continue
            assert len(orbit) == 576
            used.update(orbit)
            added.append({'word':w,'code':sum(x << (6*j) for j,x in enumerate(key))})
        return added
    six = extend(parents, 2)
    selected.extend(six)
    parents.extend(x['word'] for x in six)
    middle = extend(parents, 2)
    assert not middle
    seven = extend(parents, 3, exact=True)
    selected.extend(seven)
    assert len(six) == 32 and len(seven) == 8
    report = {'sample_sha256':hashlib.sha256(s).hexdigest(),
        'scope':'native edge projection; symmetry images of frozen full B orbit and selected suffixes',
        'base_b_edge_rows':len(rows),'paired_images_per_selected_edge':576,
        'depth_raw_new':histogram,'extension_counts':[len(six),len(seven)],'selected':selected}
    out = Path(__file__).with_name('MixedSliceTranslations.json')
    out.write_text(json.dumps(report,indent=2)+'\n')
    print(histogram, 'selected',len(selected), 'edge orbit keys',len(used))

if __name__ == '__main__':
    main()
