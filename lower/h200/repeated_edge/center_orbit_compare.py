"""CPU differential timing for the optional exact centre-orbit filter.

Stage each real pair with stage.py first. No network or GPU is used.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stages', type=Path, nargs='+')
    p.add_argument('--report', type=Path, required=True)
    p.add_argument('--repeats', type=int, default=3)
    p.add_argument('--verify', action='store_true', help='Replay the final identical outputs in both models')
    a = p.parse_args()
    if a.report.exists() or a.repeats < 1:
        p.error('use a new report path and positive repeat count')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        builds = {}
        for mode, source in [('baseline', 'scan_replay_pooled.cu'),
                             ('orbit', 'scan_replay_orbit.cu'),
                             ('fullprep', 'scan_replay_fast.cu')]:
            start = time.perf_counter()
            subprocess.run(['c++', '-O3', '-std=c++17', '-x', 'c++',
                            str(HERE/source), '-o', str(root/mode)], check=True)
            builds[mode] = time.perf_counter()-start
        jobs = [(stage.resolve(), bank) for stage in a.stages for bank in (0, 1)]
        results = {'baseline': [], 'orbit': [], 'fullprep': [], 'selective': []}
        expected = None
        for rep in range(a.repeats):
            for mode in (('baseline','orbit','fullprep','selective') if rep%2 == 0 else ('selective','fullprep','orbit','baseline')):
                manifest = root/'jobs.tsv'
                outputs = [root/f'out-{i}' for i in range(len(jobs))]
                manifest.write_text(''.join(
                    f'{stage}/input.bin\t{bank}\t{stage}/bank{bank}.tokens\t{out}\n'
                    for (stage, bank), out in zip(jobs, outputs)))
                start = time.perf_counter()
                env = dict(os.environ)
                env.pop('FTO_ORBIT_SELECTIVE', None)
                if mode == 'selective':
                    env['FTO_ORBIT_SELECTIVE'] = '1'
                executable = 'fullprep' if mode == 'selective' else mode
                subprocess.run([str(root/executable), str(manifest)], check=True, env=env)
                elapsed = time.perf_counter()-start
                signature = [(digest(out), sum(1 for _ in out.open('rb'))) for out in outputs]
                if expected is None:
                    expected = signature
                elif signature != expected:
                    raise ValueError('scanner output mismatch')
                results[mode].append(elapsed)
        verification = None
        if a.verify:
            from dual_replay import DualVerifier
            from replay_bench import fast
            import benchmark as B
            start = time.perf_counter()
            union = set()
            reports = []
            with DualVerifier(3, reverse_physical=True) as dual, fast(True):
                for j, stage in enumerate(a.stages):
                    dest = root/f'verified-{j}'
                    dest.mkdir()
                    pair = json.loads((stage/'stage.json').read_text())['pair']
                    keys, details = B.verify_pair(pair, dest, outputs[2*j:2*j+2],
                                                  union, dual=dual, chunk_play=True)
                    reports.append(details)
                    union.update(keys)
                    dual.reset()
            verification = dict(seconds=time.perf_counter()-start, unique_panel_positions=len(union),
                                pairs=reports, scope='No global credit. Union is within this panel only.')
        report = dict(scope='CPU-only pooled scanner, includes index construction, input and output; '
                            'CUDA path is uncompiled and unmeasured.',
                      stages=[json.loads((s/'stage.json').read_text()) for s in a.stages],
                      builds=builds, seconds=results, output_hashes=expected, verification=verification,
                      median_ratios={m: statistics.median(results['baseline'])/statistics.median(results[m])
                                     for m in ('orbit','fullprep','selective')})
        with a.report.open('x') as f:
            json.dump(report, f, indent=2)
            f.write('\n')
        print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
