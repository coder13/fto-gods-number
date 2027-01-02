"""Differential CPU test for the experimental centre-cache CUDA scanner."""
import argparse
import hashlib
import gzip
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
from time import perf_counter

import producer as R

HERE = Path(__file__).resolve().parent

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--tokens', type=int, default=100000)
    p.add_argument('--shared', action='store_true', help='Use eight pairs sharing source 44438')
    p.add_argument('--pipeline', action='store_true', help='Include dual replay, export and union')
    a = p.parse_args()
    if a.output.exists() or a.tokens < 1:
        p.error('fresh output and positive token count required')
    begin = perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        jobs = []
        sources = {}
        with tarfile.open(a.archive) as tar:
            for pair in ((2, 7, 13, 14, 15, 18, 19, 21) if a.shared else (0, 1, 38)):
                _, ids, _, key = R.PAIRS[pair]
                bs = R.bodies(bytes.fromhex(key), 20261231+pair)
                details = [R.setup_job(j, bs) for j in ids]
                data = bytearray(b''.join(R.moves+R.frames)+b''.join(R.END.core))
                for face, h, targets, rows, q, tind in details:
                    data += bytes([face])+R.END.trit[tind]+q+b''.join(rows)
                inp = d/f'input-{pair}'
                inp.write_bytes(data)
                for bank, (idx, _, _) in enumerate(ids):
                    path = R.SRC/f'g{idx}.right'
                    with path.open('rb') as f:
                        tokens = f.read(8*a.tokens)
                    if len(tokens) != 8*a.tokens:
                        raise ValueError('short source')
                    # Include archived known hits, even when the source prefix
                    # contains no matches. These are real source tokens.
                    suffix = f'pipeline/pair-{pair:02}/bank{bank}.hits'
                    matches = [m for m in tar.getmembers() if m.name.lstrip('./').endswith(suffix)]
                    if len(matches) > 1 or (not matches and not a.shared):
                        raise ValueError(suffix)
                    extra = set()
                    if matches:
                        for line in tar.extractfile(matches[0]):
                            fields = line.split()
                            if len(fields) == 4:
                                extra.add(int(fields[1]))
                    tokens += b''.join(t.to_bytes(8, 'little') for t in sorted(extra))
                    if idx not in sources:
                        sources[idx] = [tokens[:8*a.tokens], set()]
                    sources[idx][1].update(extra)
                    jobs.append((pair, bank, inp, idx))
        for idx, (prefix, extra) in sources.items():
            (d/f'tokens-{idx}').write_bytes(prefix+b''.join(t.to_bytes(8,'little') for t in sorted(extra)))
        builds = {}
        variants = [('original', 'scan_replay.cu'), ('cached', 'scan_replay_cached.cu'),
                    ('batch', 'scan_replay_batch.cu'), ('batch_cached', 'scan_replay_batch_cached.cu'),
                    ('batch_pooled', 'scan_replay_pooled.cu')]
        if a.pipeline:
            variants = [(n, s) for n, s in variants if n in ('batch', 'batch_cached', 'batch_pooled')]
        for name, source in variants:
            t = perf_counter()
            subprocess.run(['c++', '-O3', '-std=c++17', '-x', 'c++', str(HERE/source),
                            '-o', str(d/name)], check=True)
            builds[name] = perf_counter()-t
        setup = perf_counter()-begin
        runs = []
        reference = None
        verifier = None
        if a.pipeline:
            import benchmark as B
            from dual_replay import DualVerifier
            from replay_bench import fast
            from chunk_play import gather
            t = perf_counter()
            verifier = DualVerifier(3, reverse_physical=True)
            builds['dual_verifier'] = perf_counter()-t
            with gzip.open(B.ROOT/'results/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz', 'rt') as f:
                initial = {bytes.fromhex(l.split('\t')[1]) for l in f}
        pipeline_reference = None
        for rep in range(3):
            for name, _ in (variants if rep%2 == 0 else list(reversed(variants))):
                t = perf_counter()
                hashes = []
                counts = []
                manifest = d/'manifest'
                manifest.write_text(''.join(f'{inp}\t{bank}\t{d/f"tokens-{idx}"}\t{d/f"out-{pair}-{bank}"}\n'
                                            for pair, bank, inp, idx in jobs))
                if name.startswith('batch'):
                    subprocess.run([d/name, manifest], check=True)
                else:
                    for pair, bank, inp, idx in jobs:
                        subprocess.run([d/name, inp, str(bank), d/f'tokens-{idx}',
                                        d/f'out-{pair}-{bank}'], check=True)
                scan_seconds = perf_counter()-t
                for pair, bank, inp, idx in jobs:
                    out = d/f'out-{pair}-{bank}'
                    raw = out.read_bytes()
                    hashes.append(hashlib.sha256(raw).hexdigest())
                    counts.append(len(raw.splitlines()))
                if reference is None:
                    reference = hashes
                elif reference != hashes:
                    raise ValueError('scanner output mismatch')
                details = {}
                if verifier is not None:
                    gather.cache_clear()
                    baseline = set(initial)
                    union = set()
                    exports = []
                    for pair in dict.fromkeys(j[0] for j in jobs):
                        out = d/f'export-{rep}-{name}-{pair}'
                        out.mkdir()
                        if verifier.stream.closed:
                            verifier.reset()
                        with fast(True):
                            keys, _ = B.verify_pair(pair, out, [d/f'out-{pair}-{b}' for b in range(2)],
                                                    baseline, dual=verifier, chunk_play=True)
                        union.update(keys)
                        with gzip.open(out/'verified.tsv.gz', 'rb') as f:
                            exports.append(hashlib.sha256(f.read()).hexdigest())
                    signature = (hashlib.sha256(b''.join(sorted(union))).hexdigest(), exports)
                    if pipeline_reference is None:
                        pipeline_reference = signature
                    elif pipeline_reference != signature:
                        raise ValueError('verified pipeline mismatch')
                    details = dict(unique=len(union), fresh=len(union-initial), union_sha256=signature[0],
                                   replay_export_seconds=perf_counter()-t-scan_seconds)
                runs.append(dict(round=rep, mode=name, seconds=perf_counter()-t,
                                 scan_seconds=scan_seconds, **details))
        if verifier is not None:
            verifier.close()
    report = dict(scope='CPU scanner differential on source prefixes plus archived hit tokens; optional dual replay/export/union. '
                        'CUDA compilation and GPU performance are untested.',
                  archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest(),
                  shared_panel=a.shared, prefix_tokens_per_bank=a.tokens, setup_seconds=setup, compile_seconds=builds,
                  output_hashes=reference, hit_counts=counts, runs=runs)
    with a.output.open('x') as f:
        json.dump(report, f, indent=2)
        f.write('\n')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
