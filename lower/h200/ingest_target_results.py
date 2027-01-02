"""Replay complete copied target families and record their compact witnesses.

The caller supplies independently audited family IDs. A family is recorded only
after target_ledger has reconstructed and replayed every required position.
Incomplete copies fail closed and can be retried after the copier advances.
"""
import argparse
import fcntl
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

from target_ledger import verify_family


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--seeds', type=Path, required=True)
    ap.add_argument('--search', type=Path, required=True)
    ap.add_argument('--results', type=Path, required=True)
    ap.add_argument('families', type=int, nargs='+')
    a = ap.parse_args()
    ids = sorted(set(a.families))
    if not __debug__ or min(ids) < 31:
        raise ValueError('invalid family IDs')
    a.results.mkdir(parents=True, exist_ok=True)
    with (a.results / '.ingest.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        completed = a.results / 'completed.tsv'
        previous = completed.read_text() if completed.exists() else ''
        done = {int(line.split('\t')[0]) for line in previous.splitlines()
                if line and line.split('\t')[0] != 'family'}
        ids = [i for i in ids if i not in done]
        if not ids:
            return
        dest = a.results / 'target-ledgers'
        dest.mkdir(exist_ok=True)
        with TemporaryDirectory() as tmp:
            pilot = Path(tmp)
            prefixes = tuple(f'axis{i}.' for i in ids)
            with tarfile.open(a.seeds) as archive:
                for member in archive:
                    if (member.name.startswith(prefixes)
                            and '..' not in PurePosixPath(member.name).parts
                            and not member.issym() and not member.islnk()):
                        archive.extract(member, pilot, filter='data')
            for i in ids:
                path = dest / f'{i}.txt.gz'
                if not path.exists():
                    subprocess.run([
                        sys.executable, '-B', str(Path(__file__).with_name('target_ledger.py')),
                        '--pilot', str(pilot), '--search', str(a.search),
                        '--dest', str(dest), str(i)
                    ], check=True)
                verify_family(i, path.read_bytes())
                with completed.open('a') as out:
                    out.write(f'{i}\t23\ttarget-ledgers/{i}.txt.gz\n')
                    out.flush()
                print(f'recorded {i}', flush=True)


if __name__ == '__main__':
    main()
