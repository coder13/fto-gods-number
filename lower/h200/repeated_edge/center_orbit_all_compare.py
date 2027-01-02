"""CPU-only differential scan over all 48 frozen pairs, sharing source prefixes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

import producer as R

HERE = Path(__file__).resolve().parent

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tokens', type=int, default=100000)
    p.add_argument('--report', type=Path, required=True)
    p.add_argument('--verify', action='store_true')
    p.add_argument('--cache-preparation', action='store_true', help='Reuse immutable prepared bodies and jobs during replay')
    p.add_argument('--cache-play', action='store_true', help='Cache repeated native replay of identical states and scrambles')
    a = p.parse_args()
    if a.tokens < 1 or a.report.exists():
        p.error('positive token count and fresh report required')
    if a.cache_play and not a.verify:
        p.error('--cache-play requires --verify')
    begin = time.perf_counter()
    caches = dict(body={}, job={}, body_hits=0, job_hits=0)
    if a.cache_preparation:
        # These objects are read-only in the scanner and replay. Retain the
        # bodies themselves so their identities cannot be recycled.
        bodies, setup_job = R.bodies, R.setup_job
        def cached_bodies(edge, seed):
            key = (edge, seed)
            if key in caches['body']:
                caches['body_hits'] += 1
            else:
                caches['body'][key] = bodies(edge, seed)
            return caches['body'][key]
        def cached_job(job, bs):
            key = (tuple(job), id(bs))
            if key in caches['job']:
                caches['job_hits'] += 1
            else:
                caches['job'][key] = setup_job(job, bs)
            return caches['job'][key]
        R.bodies, R.setup_job = cached_bodies, cached_job
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source_ids = sorted({job[0] for _, jobs, _, _ in R.PAIRS for job in jobs})
        for idx in source_ids:
            src = R.SRC/f'g{idx}.right'
            if R.sha(src) != R.BY_ID[idx]['raw']:
                raise ValueError(f'source digest mismatch {idx}')
            with src.open('rb') as f:
                data = f.read(8*a.tokens)
            if len(data) != 8*a.tokens:
                raise ValueError(f'short source {idx}')
            (root/f'tokens-{idx}').write_bytes(data)
        jobs = []
        for pair, (_, pair_jobs, _, key) in enumerate(R.PAIRS):
            bs = R.bodies(bytes.fromhex(key), 20261231+pair)
            data = bytearray(b''.join(R.moves+R.frames)+b''.join(R.END.core))
            for face, _, _, rows, edge, trit in (R.setup_job(j, bs) for j in pair_jobs):
                data += bytes([face])+R.END.trit[trit]+edge+b''.join(rows)
            inp = root/f'input-{pair}'
            inp.write_bytes(data)
            for bank, (idx, _, _) in enumerate(pair_jobs):
                jobs.append((pair, bank, inp, root/f'tokens-{idx}'))
        outputs = [root/f'out-{pair}-{bank}' for pair, bank, _, _ in jobs]
        manifest = root/'jobs.tsv'
        manifest.write_text(''.join(f'{inp}\t{bank}\t{tok}\t{out}\n'
            for (_, bank, inp, tok), out in zip(jobs, outputs)))
        setup = time.perf_counter()-begin
        times = {}
        expected = None
        env = dict(os.environ)
        env.pop('FTO_ORBIT_SELECTIVE', None)
        for mode, src in [('baseline', 'scan_replay_pooled.cu'),
                          ('fast', 'scan_replay_fast.cu')]:
            subprocess.run(['c++','-O3','-std=c++17','-x','c++',str(HERE/src),
                            '-o',str(root/mode)], check=True)
            t = time.perf_counter()
            subprocess.run([str(root/mode),str(manifest)], check=True, env=env)
            times[mode] = time.perf_counter()-t
            hashes = [(R.sha(out), len(out.read_bytes().splitlines())) for out in outputs]
            if expected is None:
                expected = hashes
            elif hashes != expected:
                raise ValueError('output mismatch')
        verification = None
        if a.verify:
            from dual_replay import DualVerifier
            from replay_bench import fast
            import chunk_play
            from functools import lru_cache
            play_cache = None
            if a.cache_play:
                original_play = chunk_play.play_chunks
                @lru_cache(maxsize=32768)
                def play_cache(state, path):
                    return original_play(state, path)
                chunk_play.play_chunks = lambda state, path: play_cache(state, tuple(path))
            import benchmark as B
            t = time.perf_counter()
            union = set()
            pairs = []
            with DualVerifier(3, reverse_physical=True) as dual, fast(True):
                for pair in range(len(R.PAIRS)):
                    dest = root/f'verified-{pair}'
                    dest.mkdir()
                    keys, report = B.verify_pair(pair, dest, outputs[2*pair:2*pair+2],
                                                  union, dual=dual, chunk_play=True)
                    union.update(keys)
                    pairs.append({k: report[k] for k in ('positions','fresh','overlap')})
                    dual.reset()
            verification = dict(seconds=time.perf_counter()-t,
                                distinct_panel_positions=len(union), pairs=pairs,
                                play_cache=play_cache.cache_info()._asdict() if play_cache else None)
        report = dict(scope='CPU-only, shared source prefixes. No global credit or GPU timing.',
                      pairs=len(R.PAIRS), sources=len(source_ids), tokens_per_source=a.tokens,
                      banks=len(jobs), setup_seconds=setup, scan_seconds=times,
                      cached_preparation=a.cache_preparation,
                      cache_hits={k:caches[k] for k in ('body_hits','job_hits')},
                      raw_hits=sum(n for _, n in expected), output_hashes=expected,
                      verification=verification)
        with a.report.open('x') as f:
            json.dump(report, f, indent=2)
            f.write('\n')
        print(json.dumps({k:v for k,v in report.items() if k not in ('output_hashes','verification')}, indent=2))

if __name__ == '__main__':
    main()
