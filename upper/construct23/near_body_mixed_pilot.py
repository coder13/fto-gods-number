"""Bounded priced A-middle-B pilot; compare only the frozen three-anchor union.

Each candidate is a physical full state. No symmetry or global novelty credit.
The deterministic cap limits generated examples, not membership checks.
"""
from collections import defaultdict, Counter
from pathlib import Path
import hashlib
import gzip
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / 'lower/h200'
sys.path.insert(0, str(DATA))
from global_checker_interleaved_fiber import act, inv, mul, proj
from global_checker_route import A, B, End
from global_checker_guard_slice_seeds import S
from model import frames, play, solved, step, undo
from family_wave_dual import check


def main():
    start = time.monotonic()
    rng = random.Random(22100809)
    src = DATA / 'center-fibers-audit/near-body-route-capacity.json'
    survey = json.loads(src.read_text())['correction_witnesses']
    short = json.loads((src.parent / 'short-anchor-survey.json').read_text())['slices']
    old = json.loads((DATA / 'results/global-checker-interleaved-fiber.json').read_text())['anchor']
    manifest = json.loads((DATA / 'results/global-checker-guard-selected-slices.json').read_text())
    targets = [(r['side'], bytes.fromhex(o['representative']))
               for r in manifest['rows'] for o in r['color_orbits']]
    left, right = End(A), End(B)
    sites, edges = S[0], tuple(range(24, 36))
    assert all(side == 0 for side, _ in targets)
    ta = {proj(p, edges): i for i, p in enumerate(left.trit)}
    tb = {proj(p, edges): i for i, p in enumerate(right.trit)}
    middle, edge_map, cosets = [], {}, set()
    for b in right.moves:
        for a in left.moves:
            u = play(bytes(range(60)), (b, a))
            ue = proj(u, edges)
            assert set(ta) & {mul(mul(ue, p), inv(ue)) for p in tb} == {bytes(range(12))}
            coset = frozenset(mul(mul(p, ue), q) for p in ta for q in tb)
            if coset in cosets:
                continue
            assert not any(coset & c for c in cosets)
            cosets.add(coset)
            j = len(middle)
            middle.append(((b, a), u, inv(proj(u, sites))))
            for p, ia in ta.items():
                for q, ib in tb.items():
                    e = mul(mul(p, ue), q)
                    assert e not in edge_map
                    edge_map[e] = j, ia, ib
    assert len(middle) == 49
    rc = {p[:24]: i for i, p in enumerate(right.core)}
    assert len(rc) == 11520
    visible_corner = {act(solved[:24], p[:24]): i for i, p in enumerate(right.core)}
    assert len(visible_corner) == 11520
    assert all(p[24:36] == bytes(edges) for p in left.core + right.core)
    assert all(p[:24] == bytes(range(24)) for p in left.trit + right.trit)

    def prepare(x, word):
        assert play(x, word) in frames
        palette = bytes(x[i] for i in sites)
        ci = defaultdict(list)
        for c, p in enumerate(left.core):
            ci[act(palette, proj(p, sites))].append(c)
        ei = {c: i for i, c in enumerate(x[24:36])}
        assert len(ei) == 12
        return x, word, ci, ei

    def member(y, anchor, budget=21):
        x, word, ci, ei = anchor
        e = bytes(ei[c] for c in y[24:36])
        hit = edge_map.get(e)
        if hit is None:
            return False
        j, ia, ib = hit
        _, u, ui = middle[j]
        want = act(act(bytes(y[i] for i in sites),
                        inv(proj(right.trit[ib], sites))), ui)
        for ca in ci.get(want, ()):
            if len(word) + 2 + left.depth[81*ca+ia] > budget:
                continue
            p0 = mul(mul(mul(left.core[ca], left.trit[ia]), u), right.trit[ib])
            base = step(x, p0)
            g = visible_corner.get(base[:24])
            h = visible_corner.get(y[:24])
            if g is None or h is None:
                continue
            cb = rc.get(mul(inv(right.core[g][:24]), right.core[h][:24]))
            if cb is None:
                continue
            cost = len(word)+2+left.depth[81*ca+ia]+right.depth[81*cb+ib]
            if cost <= budget:
                p = mul(mul(mul(mul(left.core[ca], left.trit[ia]), u),
                            right.core[cb]), right.trit[ib])
                if step(x, p) == y:
                    return True
        return False

    if "--long-middle" in sys.argv:
        from model import allow, moves
        # Fixed-seed normalized words. Only the solved anchor is used for
        # construction; the three short-anchor families are the comparison.
        words, used = [], set()
        for length in (7, 8, 9):
            accepted = 0
            while accepted < 16:
                w = []
                for _ in range(length):
                    options = [m for m in range(16) if not w or allow[16*w[-1]+m]]
                    w.append(rng.choice(options))
                p = play(bytes(range(60)), w)
                if p in used:
                    continue
                used.add(p)
                words.append((tuple(w), p))
                accepted += 1
        ci = defaultdict(list)
        initial = bytes(solved[i] for i in sites)
        for c, p in enumerate(left.core):
            ci[act(initial, proj(p, sites))].append(c)
        best_l = [min(range(81), key=lambda t: left.depth[81*c+t])
                  for c in range(11520)]
        best_r = [min(range(11520), key=lambda c: right.depth[81*c+t])
                  for t in range(81)]
        inverse_trits = [inv(proj(p, sites)) for p in right.trit]
        common = [prepare(solved, ()),
                  prepare(bytes.fromhex(old["state"]),
                          tuple(int(c,16) for c in old["solving_scramble"]))]
        frozen_path = DATA / "results/global-checker-guard-slice-witnesses.tsv.gz"
        with gzip.open(frozen_path, "rt") as f:
            frozen = {bytes.fromhex(line.split()[1]) for line in f}
        short_anchors = {}
        for rid, sr in enumerate(short):
            sw = tuple(int(c,16) for c in sr["anchor_word"])
            short_anchors[rid] = prepare(play(frames[sr["anchor_frame"]], sw),
                                         tuple(undo(sw)))
        receipts, counts = {}, Counter()
        for w, p in words:
            ui = inv(proj(p, sites))
            for rid, (_, target) in enumerate(targets):
                best = None
                for ib in range(81):
                    want = act(act(target, inverse_trits[ib]), ui)
                    for ca in ci.get(want, ()):
                        ia, cb = best_l[ca], best_r[ib]
                        cost = len(w) + left.depth[81*ca+ia] + right.depth[81*cb+ib]
                        candidate = (cost, ca, ia, cb, ib)
                        if cost <= 23 and (best is None or candidate < best):
                            best = candidate
                if best is None:
                    counts["no_priced_join"] += 1
                    continue
                counts["priced_joins"] += 1
                cost, ca, ia, cb, ib = best
                path = left.path(81*ca+ia) + list(w) + right.path(81*cb+ib)
                y = play(solved, path)
                assert len(path) == cost and bytes(y[i] for i in sites) == target
                ans = undo(path)
                check(y, ans, 23)
                if y in receipts:
                    counts["duplicate"] += 1
                    continue
                anchors = [common[0], short_anchors[rid], common[1]]
                mask21 = sum(1 << i for i, a in enumerate(anchors) if member(y, a, 21))
                mask23 = sum(1 << i for i, a in enumerate(anchors) if member(y, a, 23))
                receipts[y] = dict(slice=rid, middle="".join(format(m,"x") for m in w),
                    cost=cost, solution="".join(format(m,"x") for m in ans),
                    mask21=mask21, mask23=mask23, frozen=y in frozen)
        rows = [dict(state=y.hex(), **v) for y,v in sorted(receipts.items())]
        out = dict(seed=22100809, middle_lengths=[7,8,9], words=len(words),
                   counts=dict(counts), distinct=len(rows),
                   costs=dict(sorted(Counter(r["cost"] for r in rows).items())),
                   outside_three_at21=sum(not r["mask21"] for r in rows),
                   outside_three_at23=sum(not r["mask23"] for r in rows),
                   outside_three23_and_frozen=sum(not r["mask23"] and not r["frozen"] for r in rows),
                   seconds=round(time.monotonic()-start,3),
                   scope="One cheapest join per sampled middle and named slice, solved anchor, "
                         "A-middle-B. Compared to three frozen anchors with the 49 selected "
                         "two-turn middles at both budgets. No full-family or global novelty claim.")
        with gzip.open(HERE / "long_middle_receipts.jsonl.gz", "wt") as f:
            for r in rows:
                f.write(json.dumps(r, separators=(",",":"))+"\n")
        (HERE / "long_middle_pilot.json").write_text(json.dumps(out, indent=2)+"\n")
        print(json.dumps(out, indent=2))
        return

    if "--extended-corners" in sys.argv:
        data = DATA / "center-fibers-audit"
        with gzip.open(HERE / "long_middle_receipts.jsonl.gz", "rt") as f:
            long_rows = [json.loads(line) for line in f]
        long_states = {bytes.fromhex(r["state"]) for r in long_rows}
        bases = [r for r in long_rows if r["cost"] <= 11]
        assert len(bases) == 5
        from model import identity
        with gzip.open(data / "corner-certificate.json.gz", "rt") as f:
            raw_words = json.load(f)["solutions"].values()
        loops = []
        for text in raw_words:
            w = tuple(int(c,16) for c in text)
            if len(w) <= 12 and play(identity,w)[24:] == identity[24:]:
                loops.append(w)
        with gzip.open(DATA / "results/global-checker-guard-slice-witnesses.tsv.gz", "rt") as f:
            frozen = {bytes.fromhex(line.split()[1]) for line in f}
        common = [prepare(solved, ()),
                  prepare(bytes.fromhex(old["state"]),
                          tuple(int(c,16) for c in old["solving_scramble"]))]
        seen, masks, overlap_long, overlap_frozen = set(), Counter(), 0, 0
        outside = 0
        results = []
        for r in bases:
            rid, x = r["slice"], bytes.fromhex(r["state"])
            sol = tuple(int(c,16) for c in r["solution"])
            sr = short[rid]
            sw = tuple(int(c,16) for c in sr["anchor_word"])
            anchors = [common[0], prepare(play(frames[sr["anchor_frame"]], sw),
                                          tuple(undo(sw))), common[1]]
            row_masks = Counter()
            for w in loops:
                y = play(x,w)
                assert y not in seen and bytes(y[i] for i in sites) == targets[rid][1]
                seen.add(y)
                check(y, undo(w)+list(sol), 23)
                mask = sum(1 << i for i,a in enumerate(anchors) if member(y,a,23))
                row_masks[mask] += 1
                overlap_long += y in long_states
                overlap_frozen += y in frozen
                outside += not mask and y not in long_states and y not in frozen
            masks.update(row_masks)
            results.append(dict(slice=rid, states=sum(row_masks.values()),
                                masks=dict(sorted(row_masks.items()))))
        out = dict(states=len(seen), masks=dict(sorted(masks.items())),
                   overlap_long_pilot=overlap_long, overlap_frozen=overlap_frozen,
                   outside_three23_long_and_frozen=outside, bases=len(bases),
                   loops_per_base=len(loops), slices=results,
                   seconds=round(time.monotonic()-start,3),
                   scope="Five cheapest long-middle endpoints plus labelled-body-fixed "
                         "loops at total cost <=23. Comparison to the frozen three "
                         "short-middle anchors at budget 23 and explicit banks only.")
        (HERE / "extended_corner_overlap.json").write_text(json.dumps(out, indent=2)+"\n")
        print(json.dumps(out, indent=2))
        return

    if "--all-corners" in sys.argv:
        budget = 23 if "--budget23" in sys.argv else 21
        with gzip.open(HERE / "long_middle_receipts.jsonl.gz", "rt") as f:
            long_states = {bytes.fromhex(json.loads(line)["state"]) for line in f}
        data = DATA / "center-fibers-audit"
        examples = json.loads((data / "short-anchor-survey.json").read_text())["slices"]
        bank_path = data / "corner-certificate.json.gz"
        frozen_path = DATA / "results/global-checker-guard-slice-witnesses.tsv.gz"
        with gzip.open(bank_path, "rt") as f:
            raw_words = json.load(f)["solutions"].values()
        from model import identity
        loops = []
        for text in raw_words:
            w = tuple(int(c, 16) for c in text)
            if len(w) <= 15 and play(identity, w)[24:] == identity[24:]:
                loops.append(w)
        with gzip.open(frozen_path, "rt") as f:
            frozen = {bytes.fromhex(line.split()[1]) for line in f}
        ox = bytes.fromhex(old["state"])
        ow = tuple(int(c, 16) for c in old["solving_scramble"])
        common = [prepare(solved, ()), prepare(ox, ow)]
        seen, all_masks, results = set(), Counter(), []
        outside_all = 0
        for example in examples:
            rid = example["slice"]
            ex = example["example"]
            x = bytes.fromhex(ex["state"])
            sol = tuple(int(c, 16) for c in ex["solution"])
            sw = tuple(int(c, 16) for c in short[rid]["anchor_word"])
            anchors = [common[0], prepare(play(frames[short[rid]["anchor_frame"]], sw),
                                         tuple(undo(sw))), common[1]]
            masks, overlap_frozen = Counter(), 0
            for w in loops:
                if len(w) + len(sol) > 23:
                    continue
                y = play(x, w)
                assert y not in seen and bytes(y[i] for i in sites) == targets[rid][1]
                seen.add(y)
                check(y, undo(w) + list(sol), 23)
                mask = sum(1 << i for i, a in enumerate(anchors) if member(y, a, budget))
                masks[mask] += 1
                overlap_frozen += y in frozen
                outside_all += not mask and y not in frozen and y not in long_states
            all_masks.update(masks)
            results.append(dict(slice=rid, states=sum(masks.values()),
                                masks=dict(sorted(masks.items())), frozen_overlap=overlap_frozen))
        out = dict(states=len(seen), masks=dict(sorted(all_masks.items())),
                   frozen_overlap=len(seen & frozen),
                   new_vs_three_and_frozen=sum(1 for y in seen if y not in frozen) -
                     sum(1 for r in results for mask, n in r["masks"].items() if mask for _ in range(n)),
                   baseline_budget=budget, extension_budget=23, slices=results,
                   overlap_long_pilot=len(seen & long_states),
                   outside_three_frozen_and_long=outside_all,
                   seconds=round(time.monotonic()-start, 3),
                   scope="24 frozen example endpoints with labelled-body-fixed corner words. "
                         "Exact raw-state comparison against the three selected A-middle-B "
                         "anchors per slice and frozen witness bank; no global novelty.")
        # The two baseline sets can intersect. Check that before subtracting.
        if out["frozen_overlap"]:
            out.pop("new_vs_three_and_frozen")
        name = "multi_base_corner_overlap23.json" if budget == 23 else "multi_base_corner_overlap.json"
        (HERE / name).write_text(json.dumps(out, indent=2)+"\n")
        print(json.dumps({k:v for k,v in out.items() if k != "slices"}, indent=2))
        return

    if "--weakest" in sys.argv:
        # Same three frozen anchors and 49 selected middles as the
        # global_checker_anchor_union_all census. Compare its <=21 routes.
        info = json.loads((HERE / "weakest_mixed_corner.json").read_text())
        rid = info["slice"]
        sr = short[rid]
        sw = tuple(int(c, 16) for c in sr["anchor_word"])
        ox = bytes.fromhex(old["state"])
        ow = tuple(int(c, 16) for c in old["solving_scramble"])
        anchors = [prepare(solved, ()),
                   prepare(play(frames[sr["anchor_frame"]], sw), tuple(undo(sw))),
                   prepare(ox, ow)]
        masks = Counter()
        rows = []
        with gzip.open(HERE / "weakest_mixed_corner_receipts.tsv.gz", "rt") as f:
            for line in f:
                hx, cost, word = line.split()
                y = bytes.fromhex(hx)
                ans = tuple(int(c, 16) for c in word)
                assert len(ans) == int(cost)
                check(y, ans, 23)
                assert bytes(y[i] for i in sites) == targets[rid][1]
                flags = [member(y, a) for a in anchors]
                mask = sum((1 << i) for i, hit in enumerate(flags) if hit)
                masks[mask] += 1
                rows.append(dict(state=hx, cost=int(cost), mask=mask))
        assert len({r["state"] for r in rows}) == len(rows) == info["verified_distinct"]
        out = dict(slice=rid, states=len(rows), masks=dict(sorted(masks.items())),
                   new_vs_three=sum(n for mask,n in masks.items() if not mask),
                   baseline_budget=21, extension_budget=23, seconds=round(time.monotonic()-start,3),
                   scope="Exact raw-state membership in the three frozen A-middle-B "
                         "families with 49 selected middles. No other inventories "
                         "or symmetry quotient included.", receipts=rows)
        (HERE / "weakest_mixed_corner_overlap.json").write_text(json.dumps(out, indent=2)+"\n")
        print(json.dumps({k:v for k,v in out.items() if k != "receipts"}, indent=2))
        return

    # Sample only priced right actions, rather than rejecting almost all
    # uniformly selected core indices at these tight budgets.
    affordable = {(ib, d): [cb for cb in range(11520)
                            if right.depth[81*cb+ib] <= d]
                  for ib in range(81) for d in range(12)}
    chosen = [(i, r) for i, r in enumerate(survey) if r['cost'] in (8, 9)]
    # Restrict to two anchors, one at each price, fixed before inspecting yield.
    chosen = [next(z for z in chosen if z[1]['cost'] == c) for c in (8, 9)]
    records, summaries = [], []
    for idx, row in chosen:
        x = bytes.fromhex(row['corner']) + step(solved, __import__('model').moves[0])[24:]
        solution = tuple(int(c, 16) for c in row['word'])
        check(x, solution, row['cost'])
        anchor = prepare(x, solution)
        _, _, ci, _ = anchor
        # Enumerate only compatible middle/trit/left-core choices for named
        # palettes. Keep all core preimages, including nonfree stabilizers.
        choices = []
        for rid, (_, target) in enumerate(targets):
            for j, (mw, u, ui) in enumerate(middle):
                for ib, trit in enumerate(right.trit):
                    want = act(act(target, inv(proj(trit, sites))), ui)
                    # Edge alignment is already fixed by the chosen actions.
                    ia = 0  # use actual trits below
                    for ca in ci.get(want, ()):
                        for ia in range(81):
                            remain = 21-len(solution)-2-left.depth[81*ca+ia]-right.depth[ib]
                            if remain >= 0 and affordable[ib, min(remain, 11)]:
                                choices.append((rid,j,ca,ia,ib,remain))
        rng.shuffle(choices)
        baseline_cache = {}
        seen = set()
        counts = Counter()
        # Baseline per named slice uses exactly Global's three frozen anchors.
        for rid,j,ca,ia,ib,remain in choices[:64]:
            mw,u,_ = middle[j]
            for attempt in range(2):
                cb = rng.choice(affordable[ib, min(remain, 11)])
                if right.depth[81*cb+ib] > remain:
                    continue
                ext = left.path(81*ca+ia)+list(mw)+right.path(81*cb+ib)
                y = play(x,ext)
                assert bytes(y[i] for i in sites) == targets[rid][1]
                if y in seen:
                    counts['duplicate'] += 1
                    continue
                seen.add(y)
                ans = undo(ext)+list(solution)
                check(y,ans,21)
                if rid not in baseline_cache:
                    sr = short[rid]
                    sw = tuple(int(c,16) for c in sr['anchor_word'])
                    ox = bytes.fromhex(old['state'])
                    ow = tuple(int(c,16) for c in old['solving_scramble'])
                    baseline_cache[rid] = [prepare(solved, ()),
                        prepare(play(frames[sr['anchor_frame']],sw), tuple(undo(sw))),
                        prepare(ox,ow)]
                flags = [member(y,a) for a in baseline_cache[rid]]
                counts['baseline_overlap' if any(flags) else 'new_vs_three'] += 1
                records.append(dict(anchor=idx,slice=rid,state=y.hex(),
                                    solution=''.join(format(m,'x') for m in ans),
                                    cost=len(ans),baseline=flags))
        summaries.append(dict(anchor=idx, cost=row['cost'], palette_images=len(ci),
                              max_palette_multiplicity=max(map(len,ci.values())),
                              choices=len(choices), **counts))
    # Deduplicate between the two pilot anchors as well.
    all_states = {r['state'] for r in records}
    new = {r['state'] for r in records if not any(r['baseline'])}
    out = dict(source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
               summaries=summaries, distinct_states=len(all_states),
               distinct_new_vs_three=len(new), receipts=records,
               seconds=round(time.monotonic()-start,3),
               scope='Bounded sampled physical states in selected middle order, '
                     'against the frozen three-anchor family for each named slice. '
                     'No symmetry/global novelty or extrapolation.')
    dest = Path(__file__).with_suffix('.json')
    dest.write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='receipts'},indent=2))


if __name__ == '__main__':
    main()
