"""Select shared source bundles on one token window and test a disjoint window."""
import argparse
import csv
from functools import lru_cache
import gzip
import itertools
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

import producer as R
import benchmark as B
from dual_replay import DualVerifier
from pooled_two_turn_closure import ACTIONS, body_keys, corner_key
from replay_bench import fast

HERE = Path(__file__).resolve().parent

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tokens', type=int, default=100000)
    p.add_argument('--holdout-offset', type=int, help='First held-out token index, defaults to --tokens')
    p.add_argument('--sources', type=int, default=6)
    p.add_argument('--banks', type=int, default=48)
    p.add_argument('--edge-first', action='store_true',
                   help='use exact cached edge-first canonicalization')
    p.add_argument('--reuse-preparation', action='store_true',
                   help='reuse immutable pair inputs during replay')
    p.add_argument('--fast-setup', action='store_true',
                   help='gather prepared body rows in bulk')
    p.add_argument('--report', type=Path, required=True)
    a = p.parse_args()
    if a.fast_setup and not a.reuse_preparation:
        p.error('--fast-setup requires --reuse-preparation')
    if a.tokens < 1 or a.sources < 1 or a.banks < 1 or a.report.exists():
        p.error('positive limits and fresh report required')
    offset = a.tokens if a.holdout_offset is None else a.holdout_offset
    if offset < a.tokens:
        p.error('holdout must not overlap training')
    start = time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        ids = sorted({j[0] for _, jobs, _, _ in R.PAIRS for j in jobs})
        source_banks = {i: 0 for i in ids}
        for _, jobs, _, _ in R.PAIRS:
            for idx, _, _ in jobs:
                source_banks[idx] += 1
        for idx in ids:
            path = R.SRC/f'g{idx}.right'
            if R.sha(path) != R.BY_ID[idx]['raw']:
                raise ValueError('source digest mismatch')
            with path.open('rb') as f:
                for window, token_offset in enumerate((0, offset)):
                    f.seek(8*token_offset)
                    data = f.read(8*a.tokens)
                    if len(data) != 8*a.tokens:
                        raise ValueError('short source')
                    (root/f'tokens-{idx}-{window}').write_bytes(data)
        inputs = []
        prepared = []
        for pair, (_, jobs, _, key) in enumerate(R.PAIRS):
            if a.reuse_preparation:
                item = B.prepare_pair(pair, fast_setup=a.fast_setup)
                _, bs, details = item
                prepared.append(item)
            else:
                bs = R.bodies(bytes.fromhex(key), 20261231+pair)
                details = (R.setup_job(j, bs) for j in jobs)
            data = bytearray(b''.join(R.moves+R.frames)+b''.join(R.END.core))
            for face, _, _, rows, edge, trit in details:
                data += bytes([face])+R.END.trit[trit]+edge+b''.join(rows)
            inp = root/f'input-{pair}'
            inp.write_bytes(data)
            inputs.append(inp)
        exe = root/'scan'
        subprocess.run(['c++','-O3','-std=c++17','-x','c++',str(HERE/'scan_replay_fast.cu'),
                        '-o',str(exe)], check=True)
        env = dict(os.environ)
        env.pop('FTO_ORBIT_SELECTIVE', None)
        setup = time.perf_counter()-start
        @lru_cache(maxsize=32768)
        def canonical(x):
            body, ties = body_keys(x[24:], ACTIONS)
            return body + corner_key(x[:24], ties, ACTIONS)[0]
        if a.edge_first:
            from edge_first_canonical import EdgeFirst
            edge_first = EdgeFirst()
            @lru_cache(maxsize=32768)
            def canonical(x):
                return edge_first.key(x)[0]
        sets = []
        times = []
        with DualVerifier(3, reverse_physical=True) as dual, fast(True):
            for window in range(2):
                t = time.perf_counter()
                outputs = [root/f'out-{window}-{pair}-{bank}'
                           for pair in range(len(inputs)) for bank in range(2)]
                manifest = root/'jobs'
                manifest.write_text(''.join(
                    f'{inputs[pair]}\t{bank}\t{root}/tokens-{job[0]}-{window}\t{outputs[2*pair+bank]}\n'
                    for pair, (_, jobs, _, _) in enumerate(R.PAIRS)
                    for bank, job in enumerate(jobs)))
                subprocess.run([str(exe), str(manifest)], check=True, env=env)
                scanned = time.perf_counter()
                by_source = {idx: set() for idx in ids}
                for pair, (_, jobs, _, _) in enumerate(R.PAIRS):
                    dest = root/f'verify-{window}-{pair}'
                    dest.mkdir()
                    B.verify_pair(pair, dest, outputs[2*pair:2*pair+2], set(),
                                  dual=dual, chunk_play=True,
                                  prepared=prepared[pair] if a.reuse_preparation else None)
                    dual.reset()
                    with gzip.open(dest/'verified.tsv.gz', 'rt') as f:
                        for row in csv.DictReader(f, delimiter='\t'):
                            source = jobs[int(row['bank'])][0]
                            if source != int(row['source']):
                                raise ValueError('source provenance mismatch')
                            by_source[source].add(canonical(bytes.fromhex(row['position'])))
                sets.append(by_source)
                times.append(dict(scan_seconds=scanned-t,
                                  replay_and_canonical_seconds=time.perf_counter()-scanned))
        # Python integer bitsets make the union exact on the observed orbit keys.
        universe = {x for panel in sets for values in panel.values() for x in values}
        ranks = {x: i for i, x in enumerate(sorted(universe))}
        masks = [{idx: sum(1 << ranks[x] for x in panel[idx]) for idx in ids}
                 for panel in sets]
        def union(panel, selection):
            out = 0
            for idx in selection:
                out |= masks[panel][idx]
            return out
        feasible = [s for n in range(min(a.sources, len(ids))+1)
                    for s in itertools.combinations(ids, n)
                    if sum(source_banks[i] for i in s) <= a.banks]
        if not feasible or max(map(len, feasible)) == 0:
            raise ValueError('budget admits no source')
        # Equal source count for the naive and optimized policies.
        count = max(map(len, feasible))
        same_sources = [s for s in feasible if len(s) == count]
        bank_count = max(sum(source_banks[i] for i in s) for s in same_sources)
        candidates = [s for s in same_sources if sum(source_banks[i] for i in s) == bank_count]
        naive = min(candidates)
        chosen = min(candidates, key=lambda s: (-union(0, s).bit_count(), s))
        training_all = union(0, ids)
        def score(s):
            hold = union(1, s)
            return dict(ids=s, sources=len(s), banks=sum(source_banks[i] for i in s),
                        train=union(0,s).bit_count(), holdout=hold.bit_count(),
                        holdout_not_in_any_training=(hold & ~training_all).bit_count())
        report = dict(canonicalization='edge-first' if a.edge_first else 'reference',
                      reuse_preparation=a.reuse_preparation,
                      fast_setup=a.fast_setup,
                      scope='Frozen 48-pair source bundles only. Exact full symmetry keys; '
                            'two disjoint token windows. Costs are source and bank counts, '
                            'not GPU hours or global coverage.',
                      tokens_per_source_per_window=a.tokens, holdout_offset=offset, limits=dict(sources=a.sources,banks=a.banks),
                      source_banks=source_banks, feasible_same_source_count=len(candidates),
                      setup_seconds=setup, windows=times, naive=score(naive), trained=score(chosen),
                      all_train=training_all.bit_count(), all_holdout=union(1,ids).bit_count(),
                      total_seconds=time.perf_counter()-start)
        with a.report.open('x') as f:
            json.dump(report, f, indent=2)
            f.write('\n')
        print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
