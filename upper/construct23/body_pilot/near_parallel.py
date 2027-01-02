"""Run resumable bounded direct screens over a frozen near-wave panel."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
TOP = HERE.parent


def read(path):
    return dict(line.split() for line in path.read_text().splitlines())


def main(panel, tables, workers, budgets):
    targets = read(panel / 'targets.tsv')
    done = set(read(panel / 'prefill.tsv'))
    for file in panel.glob('direct-*s.tsv'):
        done.update(read(file))
    assert done <= targets.keys()
    for seconds in budgets:
        pending = sorted(targets.keys() - done)
        if not pending:
            break
        start = time.monotonic()

        def run(worker):
            chunk = pending[worker::workers]
            if not chunk:
                return set()
            stem = f'parallel-{seconds}-{worker}'
            ids = panel / f'{stem}.ids'
            output = panel / f'direct-{stem}s.tsv'
            log = panel / f'{stem}.log'
            if output.exists() or ids.exists() or log.exists():
                raise FileExistsError(stem)
            ids.write_text(''.join(key + '\n' for key in chunk))
            with log.open('w') as stream:
                subprocess.run([
                    sys.executable, '-B', str(TOP / 'residual23/direct.py'), str(output),
                    '--tables', str(tables), '--targets', str(panel / 'targets.tsv'),
                    '--ids', str(ids), '--ms', str(seconds * 1000),
                ], stdout=stream, stderr=subprocess.STDOUT, check=True)
            found = set(read(output))
            assert found <= set(chunk)
            return found

        with ThreadPoolExecutor(max_workers=workers) as pool:
            for found in pool.map(run, range(workers)):
                done.update(found)
        print(f'{seconds}s budget: {len(done)} / {len(targets)} solved, '
              f'{time.monotonic() - start:.1f}s wall', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('round', type=int)
    parser.add_argument('--tables', required=True, type=Path)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--budgets', type=int, nargs='+', default=[3, 15, 90])
    args = parser.parse_args()
    assert args.workers > 0 and all(n > 0 for n in args.budgets)
    main(HERE / f'near-wave{args.round}', args.tables.resolve(), args.workers, args.budgets)
