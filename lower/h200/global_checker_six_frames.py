"""All goal frames on the frozen six-run physical stripe.

Compare each endpoint against the full recorded frame-zero diagonal atlas,
not just its sampled source ledger. No claim of unrestricted completeness.
"""
import gzip
import hashlib
import json
import struct
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path
from random import Random
from time import monotonic

from extend23 import check
from global_checker_adaptive_stripe import action
from global_checker_five_run_join import Transport
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import inv, mul, proj
from global_checker_route import A, B, End
from model import frames, identity, play, solved, step, undo

ROOT = Path(__file__).resolve().parent
D = ROOT / 'results'


def main():
    start = monotonic()
    stem = 'global-checker-shared-six-8x32'
    meta = json.loads((D / (stem + '.json')).read_text())
    diag = json.loads((D / 'global-checker-six-diagonal.json').read_text())
    edge = bytes.fromhex(meta['edge'])
    fixed = bytes.fromhex(meta['fixed_palette'])
    queries = [bytes.fromhex(q) for q in meta['queries']]
    colors = [sorted({solved[h] for h in sites}) for sites in S]
    enc = lambda x, s: bytes(colors[s].index(x[h]) for h in S[s])
    a, b = End(A), End(B)
    ends = (a, b)
    trs = [Transport(e, S[i]) for i, e in enumerate(ends)]
    ac = [p[:24] for p in a.core]
    bc = [p[:24] for p in b.core]
    bi = {p: i for i, p in enumerate(bc)}
    assert set(ac) == set(bc) and len(bi) == 11520
    bp = [inv(proj(p, S[1])) for p in b.core]
    bci = [inv(p) for p in bc]
    # Reconstruct the entire frame-zero diagonal recipe dictionary.
    prefixes = set()
    digest = hashlib.sha256()
    with gzip.open(D / (stem + '.tsv.gz'), 'rb') as f:
        for line in f:
            digest.update(line)
            qi, ci, d, ti, *cs = map(int, line.split())
            prefixes.add((ti, *cs[:5]))
    assert digest.hexdigest() == diag['source_sha256']
    recipes = defaultdict(dict)
    for key in sorted(prefixes):
        ti, *cs = key
        ts = meta['tuples'][ti]
        p, price = identity, 0
        for j, (c, t) in enumerate(zip(cs, ts)):
            end = ends[j % 2]
            p = mul(mul(p, end.core[c]), end.trit[t])
            price += end.depth[81 * c + t]
        p = mul(p, b.trit[ts[5]])
        x = step(solved, p)
        assert x[24:36] == edge and enc(x, 0) == fixed
        P = bi[p[:24]]
        q = action(enc(x, 1), bp[P])
        n = ts[5]
        old = recipes[q].get((P, n))
        if old is None or price < old:
            recipes[q][P, n] = price

    def prior_price(y, g):
        q = action(y, bp[g])
        best = 255
        for (P, n), cost in recipes.get(q, {}).items():
            last = bi[mul(bci[P], bc[g])]
            best = min(best, cost + b.depth[81 * last + n])
        return best

    # Physical corner coordinates use the common frame-zero core index.
    visible0 = {step(solved[:24], p): bi[p] for p in bc}
    assert len(visible0) == 11520
    baseline = [{}, {}]
    # Only endpoint queries made by the additional frames need membership
    # checks. Cache them across both frames.
    price_cache = {}
    def baseline_price(qi, g):
        k = qi, g
        if k not in price_cache:
            price_cache[k] = prior_price(queries[qi], g)
        return price_cache[k]

    strata = {'sample': range(32), 'nonfree_controls': range(32, len(queries))}
    baseline = {name: {str(d): sum(baseline_price(qi,g) <= d
                    for qi in ids for g in range(11520)) for d in (21,23)}
                for name, ids in strata.items()}
    # Every original recorded endpoint must be in the reconstructed baseline.
    with gzip.open(D / (stem + '.tsv.gz'), 'rt') as f:
        for line in f:
            qi, ci, price, *_ = map(int, line.split())
            g = visible0[step(solved[:24], ac[ci])]
            assert baseline_price(qi,g) <= price

    ed = tuple(range(24, 36))
    at, bt = ([proj(p, ed) for p in end.trit] for end in ends)
    am, bm = ([min(end.depth[81*c+t] for c in range(11520))
               for t in range(81)] for end in ends)
    suffix = defaultdict(list)
    for l, q in enumerate(bt):
        for m, p in enumerate(at):
            qp = mul(q, p)
            for n, r in enumerate(bt):
                suffix[mul(qp, r)].append((bm[l]+am[m]+bm[n], l, m, n))

    def edge_tuples(frame):
        target = mul(inv(bytes(v-24 for v in frame[24:36])), bytes(v-24 for v in edge))
        matches = []
        for i, p in enumerate(at):
            for j, q in enumerate(bt):
                pq = mul(p, q)
                for k, r in enumerate(at):
                    rel = mul(inv(mul(pq, r)), target)
                    for cost, l, m, n in suffix.get(rel, ()):
                        d = am[i]+bm[j]+am[k]+cost
                        if d <= 23:
                            matches.append((d, (i,j,k,l,m,n)))
        return [t for d,t in sorted(matches)[:8]], len(matches)

    all_prices = {}
    reports = []
    records = []
    added_recipes = {}
    endpoint_tests = defaultdict(dict)
    with tempfile.TemporaryDirectory(prefix='fto-six-frames-') as tmp:
        tmp = Path(tmp)
        exe = tmp / 'join'
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_shared_six.cpp'),
                        '-o',str(exe)], check=True)
        for fi in range(1, len(frames)):
            frame = frames[fi]
            tuples, edge_count = edge_tuples(frame)
            assert len(tuples) == 8
            if fi == 1:
                with (tmp/'tables').open('wb') as out:
                    for s, end in enumerate(ends):
                        tr = trs[s]
                        out.write(end.depth); out.write(b''.join(tr.core))
                        out.write(b''.join(proj(p,S[s]) for p in ends[1-s].trit))
                        # Replaced below for the second frame.
                        out.write(enc(frame,s))
                        out.write(struct.pack('<I',len(tr.stab)))
                        for st in tr.stab:
                            out.write(struct.pack('<I',len(st))); out.write(b''.join(st))
                        for x,(o,t) in tr.which.items():
                            out.write(struct.pack('<IHH',sum(v<<(2*i) for i,v in enumerate(x)),
                                                  o,tr.index[t]))
                table_size = (tmp/'tables').stat().st_size
                # Locate the two frame-dependent 12-byte palettes in the table.
                data = bytearray((tmp/'tables').read_bytes())
                offsets = []
                off = 0
                for s, end in enumerate(ends):
                    off += len(end.depth) + 11520*12 + 81*12
                    offsets.append(off); off += 12
                    tr = trs[s]; off += 4 + sum(4+12*len(st) for st in tr.stab) + 369600*8
                assert off == table_size
            for s, off in enumerate(offsets):
                data[off:off+12] = enc(frame,s)
            with (tmp/'tables').open('r+b') as out:
                for s, off in enumerate(offsets):
                    out.seek(off); out.write(data[off:off+12])
            with (tmp/'input').open('wb') as out:
                out.write(fixed); out.write(struct.pack('<ii',len(queries),len(tuples)))
                out.write(b''.join(queries))
                for t in tuples: out.write(bytes(t))
                out.write(frame[:24]); out.write(b''.join(ac)); out.write(b''.join(bc))
            tick = monotonic()
            proc = subprocess.run([str(exe),str(tmp/'tables'),str(tmp/'input')],cwd=tmp,
                                  capture_output=True,text=True,check=True,timeout=45)
            native_seconds = monotonic()-tick
            counts = {name: {d:dict(total=0, prior=0, new=0, earlier_frames=0, fresh=0)
                      for d in (21,23)} for name in strata}
            replays = 0
            rows = []
            frame_prefixes = set()
            for line in (tmp/'shared-six.tsv').read_text().splitlines():
                qi, ci, price, ti, *raw = map(int,line.split())
                ca, cb = raw[::2], raw[1::2]
                cs = [v for pair in zip(ca,cb) for v in pair]
                p, d = identity, 0
                for j,(c,t) in enumerate(zip(cs,tuples[ti])):
                    end = ends[j%2]
                    p = mul(mul(p,end.core[c]),end.trit[t])
                    d += end.depth[81*c+t]
                x = step(frame,p)
                assert d == price <= 23 and x[24:36] == edge
                assert enc(x,0) == fixed and enc(x,1) == queries[qi]
                g = visible0[x[:24]]
                q = action(enc(x,1),bp[g])
                endpoint_tests[q][g] = min(d,endpoint_tests[q].get(g,255))
                frame_prefixes.add((ti,*cs[:5]))
                k = qi,g
                old = baseline_price(qi,g)
                earlier = all_prices.get(k,255)
                name = 'sample' if qi < 32 else 'nonfree_controls'
                for budget in (21,23):
                    if d > budget: continue
                    c = counts[name][budget]; c['total'] += 1
                    if old <= budget: c['prior'] += 1
                    else:
                        c['new'] += 1
                        if earlier <= budget: c['earlier_frames'] += 1
                        else: c['fresh'] += 1
                if d < min(old, earlier):
                    rows.append((fi,qi,g,d,ti,*cs))
                if len(rows) <= 8 and d < min(old, earlier):
                    word = []
                    for j,(c,t) in enumerate(zip(cs,tuples[ti])):
                        word += ends[j%2].path(81*c+t)
                    assert len(word) == d and play(frame,word) == x
                    check(x,undo(word),23)
                    replays += 1
                all_prices[k] = min(d,earlier)
            # Each recorded prefix supplies a full diagonal recipe, not just
            # the sampled endpoint that exposed it. Charge the final trit
            # together with the last B core, as in the frame-zero atlas.
            for key in sorted(frame_prefixes):
                ti, *cs = key
                ts = tuples[ti]
                p, cost = identity, 0
                for j,(c,t) in enumerate(zip(cs,ts)):
                    end = ends[j%2]
                    p = mul(mul(p,end.core[c]),end.trit[t])
                    cost += end.depth[81*c+t]
                p = mul(p,b.trit[ts[5]])
                x = step(frame,p)
                assert x[24:36] == edge and enc(x,0) == fixed
                P = visible0[x[:24]]
                q = action(enc(x,1),bp[P]); n = ts[5]
                old = recipes[q].get((P,n),255)
                if cost < old:
                    recipes[q][P,n] = cost
                    added_recipes[q,P,n] = (cost,fi,ti,*cs)
            records.extend(rows)
            reports.append(dict(frame=fi,edge_tuples=edge_count,selected_tuples=tuples,
                budgets=counts, recorded_prefixes=len(frame_prefixes), dual_replays=replays,
                native_seconds=round(native_seconds,3),
                native_log=proc.stderr.strip()))
        # Reuse the checked diagonal union engine. The cap bounds the number
        # of group translations used to construct cached shifted masks.
        shifts = {(P,n,min(11,d-cost)) for rs in recipes.values()
                  for (P,n),cost in rs.items() for d in (21,23) if cost <= d}
        assert endpoint_tests.keys() <= recipes.keys()
        hist = [[0]*12 for _ in range(81)]
        for n in range(81):
            for c in range(11520):
                hist[n][b.depth[81*c+n]] += 1
        work = sum(sum(hist[n][:lim+1]) for P,n,lim in shifts)
        assert work <= 100_000_000, f'diagonal translation cap: {work}'
        with (tmp/'diagonal-in').open('wb') as out:
            out.write(b''.join(bc)); out.write(b.depth)
            out.write(struct.pack('<i',len(recipes)))
            for q, rs in sorted(recipes.items()):
                ts = endpoint_tests.get(q,{})
                out.write(struct.pack('<Iii',sum(v<<(2*i) for i,v in enumerate(q)),len(rs),len(ts)))
                for (P,n),cost in rs.items(): out.write(struct.pack('<HBB',P,n,cost))
                for g,cost in ts.items(): out.write(struct.pack('<HBB',g,cost,0))
        dex = tmp/'diagonal'
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_six_diagonal.cpp'),
                        '-o',str(dex)],check=True)
        tick = monotonic()
        proc = subprocess.run([str(dex),str(tmp/'diagonal-in'),str(tmp/'diagonal-out')],
                              capture_output=True,text=True,check=True,timeout=60)
        diagonal_seconds = monotonic()-tick
        counts_raw = (tmp/'diagonal-out').read_bytes()
        dc = [tuple(map(int,l.split())) for l in counts_raw.splitlines()]
        by_q = {q:(u,v) for q,u,v in dc}
        pack = lambda q: sum(v<<(2*i) for i,v in enumerate(q))
        # Independent explicit last-core enumeration on new and nonfree keys.
        rng = Random(20270103)
        new_keys = sorted({q for q,P,n in added_recipes})
        nonfree = [q for q in new_keys if len(trs[1].stab[trs[1].which[q][0]]) > 1]
        audit_keys = set(rng.sample(new_keys,min(8,len(new_keys))))
        audit_keys.update(rng.sample(nonfree,min(8,len(nonfree))))
        for q in audit_keys:
            masks = [set(),set()]
            for (P,n),cost in recipes[q].items():
                for last in range(11520):
                    price = cost+b.depth[81*last+n]
                    if price > 23: continue
                    g = bi[mul(bc[P],bc[last])]
                    masks[1].add(g)
                    if price <= 21: masks[0].add(g)
            assert tuple(map(len,masks)) == by_q[pack(q)]
        diagonal = {str(d):sum(row[i] for row in dc) for i,d in enumerate((21,23),1)}
        assert diagonal['21'] >= diag['budgets']['21']['states']
        assert diagonal['23'] >= diag['budgets']['23']['states']
        count_path = D/'global-checker-six-frames-diagonal-counts.tsv.gz'
        count_path.write_bytes(gzip.compress(counts_raw,mtime=0))
        recipe_raw = ''.join('\t'.join(map(str,(sum(v<<(2*i) for i,v in enumerate(q)),P,n,*v)))+'\n'
            for (q,P,n),v in sorted(added_recipes.items())).encode()
        recipe_path = D/'global-checker-six-frames-recipes.tsv.gz'
        recipe_path.write_bytes(gzip.compress(recipe_raw,mtime=0))
        # Reconstruct representative new prefixes and a compatible last core.
        # All remaining endpoint memberships were checked in the native union.
        replayed = 0
        replay_candidates = list(added_recipes.items())
        rng.shuffle(replay_candidates)
        for (q,P,n),(cost,fi,ti,*cs) in replay_candidates:
            last = next((c for c in range(11520) if cost+b.depth[81*c+n] <= 23),None)
            if last is None: continue
            tuples = reports[fi-1]['selected_tuples']; ts = tuples[ti]
            word = []
            for j,(c,t) in enumerate(zip(cs,ts)):
                word += ends[j%2].path(81*c+t)
            word += b.path(81*last+n)
            x = play(frames[fi],word)
            g = visible0[x[:24]]
            assert len(word) == cost+b.depth[81*last+n] <= 23
            assert x[24:36] == edge and enc(x,0) == fixed and action(enc(x,1),bp[g]) == q
            check(x,undo(word),23); replayed += 1
            if replayed == 24: break
    raw = ''.join('\t'.join(map(str,r))+'\n' for r in records).encode()
    ledger = D/'global-checker-six-frames-fresh.tsv.gz'
    ledger.write_bytes(gzip.compress(raw,mtime=0))
    union = {name: {str(d): baseline[name][str(d)] + sum(
                r['budgets'][name][d]['fresh'] for r in reports) for d in (21,23)}
             for name in strata}
    result = dict(source=stem,source_sha256=digest.hexdigest(),frames=list(range(len(frames))),
        queries=len(queries),sample_queries=32,nonfree_controls=4,baseline=baseline,reports=reports,
        union=union,
        diagonal=dict(states=diagonal, added_at={str(d):diagonal[str(d)]-diag['budgets'][str(d)]['states']
            for d in (21,23)}, normalized_keys=len(recipes), new_or_cheaper_recipes=len(added_recipes),
            group_translations_bound=work, native_seconds=round(diagonal_seconds,3),
            native_log=proc.stderr.strip(), endpoints_checked=sum(map(len,endpoint_tests.values())),
            dual_replays=replayed, direct_core_audit_keys=len(audit_keys),
            nonfree_audit_candidates=len(nonfree),
            complete_normalized_keys={str(d):sum(row[i]==11520 for row in dc)
                for i,d in enumerate((21,23),1)}, counts_file=count_path.name,
            counts_sha256=hashlib.sha256(counts_raw).hexdigest(), recipes_file=recipe_path.name,
            recipes_sha256=hashlib.sha256(recipe_raw).hexdigest()),
        fresh_ledger=ledger.name,fresh_sha256=hashlib.sha256(raw).hexdigest(),
        improved_price_rows=len(records),total_seconds=round(monotonic()-start,3),
        scope='All goal frames, eight lowest edge-price tuples each. Exact union vs full '
              'recorded frame-zero diagonal atlas and preceding frames on the same 36 palettes. '
              'No comparison with other historical inventories; no full slice claim.')
    (D/'global-checker-six-frames.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
