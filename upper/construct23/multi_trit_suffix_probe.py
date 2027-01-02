"""Probe fixed suffixes on all B trits; count distinct noncorner readings.

The finite probe uses physical moves. Corner-core choices are omitted;
base readings are unaffected by the corner-only factor.
"""
import ast
import collections
import hashlib
import json
import itertools
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lower/h200"))
from model import frames, identity, moves, play, step  # noqa: E402

B = (3, 4, 6, 7)
SITES = set(range(24, 36)) | {36 + 3*f + j for f in B for j in range(3)}
SLOT = (45,46,47,48,49,50,54,55,56,57,58,59)
COLORS = bytes((39,39,39,40,40,42,40,43,43,43,42,42))
HEAD, TAIL = [8,10,5,8], [9]


def suffixes():
    text = (ROOT / 'upper/construct23/MixedSliceTranslations.lean').read_text()
    literal = text.split('def suffix (a : Fin 81) : List Move :=', 1)[1].split('.getD', 1)[0].strip()
    ws = ast.literal_eval(literal[1:].split(" : List (List Move)", 1)[0])
    assert len(ws) == 81 and max(map(len, ws)) <= 7
    return ws


def trit_words():
    # Project to edges and the four B face centers. BFS retains one
    # physical word per projected action, without searching corner cores.
    gens = [m for f in B for m in (f, f+8)]
    projected = {m: bytes(moves[m][i] if i in SITES else i for i in identity)
                 for m in gens}
    words = [[]]
    actions = [identity]
    seen = {identity}
    for p, word in zip(actions, words):
        for m in gens:
            q = step(p, projected[m])
            if q not in seen:
                seen.add(q)
                actions.append(q)
                words.append(word + [m])
    assert len(words) == 81
    assert all(step(identity, play(identity, w))[i] == p[i]
               for p,w in zip(actions,words) for i in SITES)
    return words


def core_actions():
    gens = [m for f in B for m in (f, f+8)]
    restricted = [bytes(moves[m][i] if i not in SITES else i for i in identity)
                  for m in gens]
    actions, seen = [identity], {identity}
    for p in actions:
        for g in restricted:
            q = step(p, g)
            if q not in seen:
                seen.add(q)
                actions.append(q)
    assert len(actions) == 11520
    head = play(frames[1], HEAD)
    colors = [frozenset(head[p[i]] for p in actions) for i in identity]
    return colors


def normalized_words(depth):
    yield ()
    for length in range(1, depth + 1):
        for w in itertools.product(range(16), repeat=length):
            # Same-face neighbors can always be combined at no extra cost.
            if all(a % 8 != b % 8 for a,b in zip(w,w[1:])):
                yield w


def search(depth):
    trits = trit_words()
    core_colors = core_actions()
    starts = [play(frames[1], HEAD + w + TAIL) for w in trits]
    found = {}
    uniform = {}
    uniform_base = {}
    words_seen = hits = 0
    for word in normalized_words(depth):
        words_seen += 1
        perm = play(identity, word)
        pulled = tuple(perm[i] for i in SLOT)
        for e, start in enumerate(starts):
            if bytes(start[i] for i in pulled) != COLORS:
                continue
            hits += 1
            end = step(start, perm)
            # A core can vary the selected colors. Only retain a pair if
            # all 11,520 cores yield the same twelve slice readings.
            trit_perm = play(identity, trits[e])
            selected_src = play(identity, TAIL + list(word))
            if all(core_colors[trit_perm[selected_src[i]]] == {COLORS[j]}
                   for j,i in enumerate(SLOT)):
                key_uniform = end[24:]
                # A full base signature separates families only if every
                # noncorner reading is constant across the core factor.
                if all(len(core_colors[trit_perm[selected_src[i]]]) == 1
                       for i in range(24, 60)):
                    uniform_base[key_uniform] = (word, e)
                old_uniform = uniform.get(key_uniform)
                if old_uniform is None or len(word) < len(old_uniform[0]):
                    uniform[key_uniform] = (word,e)
            key = end[24:]
            old = found.get(key)
            if old is None or len(word) < len(old[0]):
                found[key] = (word, e)
    hist = collections.Counter(len(w) for w,e in found.values())
    return dict(depth=depth, normalized_suffix_words=words_seen,
                compatible_word_trit_pairs=hits,
                distinct_base_readings=len(found),
                shortest_suffix_histogram=dict(sorted(hist.items())),
                uniform_slice_base_readings=len(uniform),
                uniform_full_base_readings=len(uniform_base),
                uniform_representatives=[dict(word=list(w), trit_probe=e, base_hex=b.hex())
                                         for b,(w,e) in sorted(uniform.items())],
                representatives=[dict(word=list(w), trit_probe=e, base_hex=b.hex())
                                 for b,(w,e) in sorted(found.items())])


def main():
    ws = suffixes()
    trits = trit_words()
    base = play(frames[1], HEAD)
    offers = []
    for a, suffix in enumerate(ws):
        for e, trit in enumerate(trits):
            state = play(base, trit + TAIL + suffix)
            if bytes(state[i] for i in SLOT) != COLORS:
                continue
            # The full B core has an <=11 word, even if this particular
            # representative of its trit has a different length.
            offers.append((a,e,state[24:]))
    unique = {}
    for a,e,base_read in offers:
        unique.setdefault(base_read, []).append((a,e))
    rows = [{"suffix": a, "trit_probe": e, "base_hex": b.hex()}
            for b, pairs in sorted(unique.items()) for a,e in pairs[:1]]
    print(json.dumps({
        "suffixes": len(ws), "trit_actions": len(trits),
        "slice_compatible_pairs": len(offers),
        "distinct_noncorner_readings": len(unique),
        "pairs_by_suffix": dict(sorted(collections.Counter(a for a,e,_ in offers).items())),
        "states_if_each_base_has_11520_corners": len(unique)*11520,
        "scope": "native fixed-frame base readings; no global novelty claim",
        "representatives": rows,
    }, indent=2))

def edge_search(depth):
    """Bounded suffix search with bitsets for the 81 trit controls.

    Keep only structurally tip-free selected reads and one route per
    physical edge signature. This is a candidate generator, not a proof.
    """
    assert 0 <= depth <= 5
    trits = trit_words()
    starts = [play(frames[1], HEAD + v + TAIL) for v in trits]
    masks = [collections.defaultdict(int) for _ in identity]
    for e,s in enumerate(starts):
        for j,c in enumerate(s):
            masks[j][c] |= 1 << e
    old = {play(frames[1], HEAD + [3,12,11,12,3,12,11,12] + TAIL + w)[24:36]
           for w in suffixes()}
    tip2 = {36,37,38,39,40,41,51,52,53,42,43,44}
    tail_perm = play(identity, TAIL)
    bmove = [3,4,7,6,11,12,15,14]
    inverse_bmove = {m:i for i,m in enumerate(bmove)}
    found = {}
    counts = collections.Counter()
    def visit(word, perm):
        counts['words'] += 1
        selected = tuple(perm[j] for j in SLOT)
        if all(j >= 24 and tail_perm[j] not in tip2 for j in selected):
            mask = (1 << len(starts)) - 1
            for j,col in zip(selected, COLORS):
                mask &= masks[j].get(col, 0)
                if not mask:
                    break
            while mask:
                bit = mask & -mask
                e = bit.bit_length() - 1
                mask ^= bit
                counts['compatible'] += 1
                edge = bytes(starts[e][perm[j]] for j in range(24,36))
                if edge in old:
                    continue
                candidate = (tuple(inverse_bmove[m] for m in trits[e]), word)
                if edge not in found or len(word) < len(found[edge][1]):
                    found[edge] = candidate
        if len(word) < depth:
            for m in range(16):
                if not word or word[-1] % 8 != m % 8:
                    visit(word + (m,), step(perm, moves[m]))
    visit((), identity)
    return dict(depth=depth, counts=dict(counts), baseline_edges=len(old),
                new_edges=len(found),
                suffix_length_histogram=dict(sorted(collections.Counter(
                    len(w) for v,w in found.values()).items())),
                controls=[dict(shift_word=list(v), suffix=list(w), edge_hex=e.hex())
                          for e,(v,w) in sorted(found.items())])


def audit():
    lean = (ROOT / 'upper/construct23/MultiTritSuffix.lean').read_text()
    literal = lean.split('def controls : List (List Shift × List Move) :=', 1)[1].split('\ndef item', 1)[0].strip()
    controls = ast.literal_eval(literal)
    assert len(controls) == 96
    bmove = [3,4,7,6,11,12,15,14]
    mid = [3,12,11,12,3,12,11,12]
    old = [play(frames[1], HEAD + mid + TAIL + w)[24:36] for w in suffixes()]
    assert len(set(old)) == 81
    core_colors = core_actions()
    new = []
    rows = []
    for v,w in controls:
        assert len(w) <= 5 and all(0 <= i < 8 for i in v)
        actual = [bmove[i] for i in v]
        tail_perm = play(identity, actual + TAIL + w)
        assert all(core_colors[tail_perm[j]] == {COLORS[k]}
                   for k,j in enumerate(SLOT))
        state = play(frames[1], HEAD + actual + TAIL + w)
        edge = state[24:36]
        assert edge not in old and edge not in new
        new.append(edge)
        rows.append(dict(shift_word=v, suffix=w, edge_hex=edge.hex(),
                         turn_bound=16+len(w)))
    return dict(lean_source_sha256=hashlib.sha256(lean.encode()).hexdigest(),
                prior_families=81, additional_families=96,
                corners_per_family=11520, additional_fixed_frame_states=1105920,
                combined_fixed_frame_states=2039040, controls=rows,
                scope='Fixed selected slice and frame, disjoint from the 81 translated families only. '
                      'The Lean file proves the full physical statements.')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--audit':
        print(json.dumps(audit(), indent=2))
    elif len(sys.argv) > 2 and sys.argv[1] == '--edges':
        print(json.dumps(edge_search(int(sys.argv[2])), indent=2))
    elif len(sys.argv) > 1:
        print(json.dumps(search(int(sys.argv[1])), indent=2))
    else:
        main()
