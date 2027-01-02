"""Record independently replayed positive ledgers without a live search copy.

Uses the same lock and catalogue-bound verification as target ingestion.
Existing records and evidence are never replaced.
"""
import argparse
import fcntl
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from model import require
from target_ledger import verify_family


def record(results, family, source):
    require(__debug__, 'enable assertions')
    data = source.read_bytes()
    verify_family(family, data)
    results.mkdir(parents=True, exist_ok=True)
    with (results / '.ingest.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        completed = results / 'completed.tsv'
        lines = completed.read_text().splitlines()
        require(lines and lines[0].split() == ['family', 'max_supplied', 'evidence'],
                'invalid ledger header')
        if any(int(line.split()[0]) == family for line in lines[1:] if line):
            return False
        dest = results / 'target-ledgers' / f'{family}.txt.gz'
        dest.parent.mkdir(exist_ok=True)
        if not dest.exists():
            with NamedTemporaryFile(dir=dest.parent) as tmp:
                tmp.write(data)
                tmp.flush()
                os.fsync(tmp.fileno())
                os.link(tmp.name, dest)
        # An interrupted earlier ingestion may already have written a file.
        verify_family(family, dest.read_bytes())
        with completed.open('a') as out:
            out.write(f'{family}\t23\ttarget-ledgers/{family}.txt.gz\n')
            out.flush()
            os.fsync(out.fileno())
        return True


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--results', type=Path, required=True)
    ap.add_argument('ledgers', nargs='+', type=Path, help='files named FAMILY.txt.gz')
    a = ap.parse_args()
    for path in a.ledgers:
        family = int(path.name.split('.')[0].removeprefix('fto-assist-'))
        print(family, 'recorded' if record(a.results, family, path) else 'already recorded',
              flush=True)


if __name__ == '__main__':
    main()
