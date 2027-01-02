"""Compare explicit and inverse-only physical replay on identical records."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
from time import perf_counter

from dual_replay import tables
from extend23 import check

HERE = Path(__file__).resolve().parent

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--repeat', type=int, default=16)
    p.add_argument('--rounds', type=int, default=5)
    a = p.parse_args()
    if a.output.exists() or a.repeat < 1 or a.rounds < 1:
        p.error('fresh output and positive repeat/rounds required')
    start = perf_counter()
    rows = []
    with tarfile.open(a.archive) as tar:
        for pair in (0, 1, 38):
            suffix = f'serial/pair-{pair:02}/verified.tsv.gz'
            matches = [m for m in tar.getmembers() if m.name.lstrip('./').endswith(suffix)]
            if len(matches) != 1:
                raise ValueError(suffix)
            with tar.extractfile(matches[0]) as raw, gzip.GzipFile(fileobj=raw) as z:
                for row in csv.DictReader((s.decode() for s in z), delimiter='\t'):
                    x = bytes.fromhex(row['position'])
                    w = tuple(int(c, 16) for c in row['solution']) if row['solution'] != '-' else ()
                    if len(x) != 60 or len(w) > 23:
                        raise ValueError('record')
                    rows.append((x, w))
    if not rows:
        raise ValueError('empty')
    for x, w in rows[::max(1, len(rows)//64)]:
        check(x, w)
    records = b''.join(x + bytes([len(w)]) + bytes(w) + bytes(23-len(w)) for x, w in rows)
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d/'tables').write_bytes(tables())
        with (d/'records').open('wb') as f:
            for _ in range(a.repeat):
                f.write(records)
        builds = {}
        for label, source in [('forward', 'chunk_replay.cpp'), ('reverse', 'reverse_replay.cpp')]:
            t = perf_counter()
            subprocess.run(['c++', '-O3', '-std=c++17', str(HERE/source), '-o', str(d/label)], check=True)
            builds[label] = perf_counter()-t
        def run(label, path):
            return subprocess.run([d/label, d/'tables', path, '3'], capture_output=True, text=True)
        first = records[:84]
        controls = [bytes([255])+first[1:], first[:60]+bytes([24])+first[61:],
                    first[:-1], first[:61]+bytes([255])+first[62:]]
        for bad in controls:
            (d/'bad').write_bytes(bad)
            for label in builds:
                if run(label, d/'bad').returncode == 0:
                    raise ValueError('accepted malformed record')
        setup = perf_counter()-start
        runs = []
        for i in range(a.rounds):
            for label in (('forward', 'reverse') if i % 2 == 0 else ('reverse', 'forward')):
                t = perf_counter()
                result = run(label, d/'records')
                elapsed = perf_counter()-t
                if result.returncode or int(result.stdout) != len(rows)*a.repeat:
                    raise ValueError((label, result.stderr))
                runs.append(dict(round=i, variant=label, seconds=elapsed))
    report = dict(scope='CPU replay only. Repeated frozen records amplify timing, with no additional unique credit.',
                  archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest(),
                  records_sha256=hashlib.sha256(records).hexdigest(), unique_input_rows=len(rows),
                  repetitions=a.repeat, compile_seconds=builds, setup_seconds=setup,
                  malformed_controls=len(controls), runs=runs)
    with a.output.open('x') as f:
        json.dump(report, f, indent=2)
        f.write('\n')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
