"""Try bounded CPU solutions for a nearly covered copied family.

This reads a snapshot and its seed archive without changing either. Only a
fully replayed positive ledger can be written. Failure means unknown.
"""
import argparse
from itertools import chain
from pathlib import Path, PurePosixPath
import tarfile
from tempfile import TemporaryDirectory

from audit_rows import extra_words
from cpu_assist import checked, helper, position, supplied, universe
from model import close_corners, play, require, solved
from pilot_rows import load_rows
from positive_bank import select
from run import parse
from target_ledger import assemble, catalogue_bases


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--search', type=Path, required=True)
    ap.add_argument('--seeds', type=Path, required=True)
    ap.add_argument('--family', type=int, required=True)
    ap.add_argument('--binary', type=Path, required=True)
    ap.add_argument('--tables', type=Path, required=True)
    ap.add_argument('--threads', type=int, default=2)
    ap.add_argument('--ms', type=int, default=60000)
    ap.add_argument('--max-missing', type=int, default=16)
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args()
    require(__debug__ and a.max_missing > 0, 'invalid settings')
    base = catalogue_bases()[a.family]
    body = play(solved, parse(base))[24:]
    words = []
    with TemporaryDirectory() as tmp:
        pilot = Path(tmp)
        with tarfile.open(a.seeds) as archive:
            for member in archive:
                if (member.name.startswith(f'axis{a.family}.') and
                        '..' not in PurePosixPath(member.name).parts and
                        not member.issym() and not member.islnk()):
                    archive.extract(member, pilot, filter='data')
        for root in (pilot, a.search):
            for depth in (22, 23):
                folder = root / f'axis{a.family}.{depth}'
                if (folder / 'plan.json').is_file():
                    words.extend(load_rows(folder, base, depth, for_ledger=True)[1].items())
        bank = select({a.family}).get(f'data/pilot/axis{a.family}.tsv')
        if bank:
            path = pilot / 'bank.tsv'
            path.write_bytes(bank)
            words.extend(extra_words(path, body))
        for rows, _ in supplied(a.search / f'axis{a.family}.23', a.family, base):
            words.extend(rows.items())
        covered = close_corners(base, {key for key, _ in words})
        missing = set(universe()) - covered
        print('family', a.family, 'missing', len(missing), flush=True)
        if len(missing) > a.max_missing:
            print('Skipped: too many missing rows for bounded assistance.')
            return
        if missing:
            with helper(a.binary, a.tables, a.threads, a.ms) as proc:
                require(proc.stdout.readline() == b'ready\n', 'CPU handshake')
                while missing:
                    key = min(missing)
                    raw = position(base, key)
                    require(proc.stdin.write((raw + '\n').encode('ascii')) == 73, 'CPU write')
                    reply = proc.stdout.readline()
                    require(reply.endswith(b'\n'), 'CPU stopped')
                    echo, word = reply[:-1].decode('ascii').split('\t')
                    require(echo == raw, 'CPU response mismatch')
                    if not word:
                        print('Unknown after bounded CPU attempt; no ledger written.')
                        return
                    rows = checked(base, key, raw, word)
                    words.extend(rows.items())
                    missing.difference_update(close_corners(base, rows))
        data, record = assemble(a.family, base, words)
        with a.output.open('xb') as out:
            out.write(data)
        print('Verified positive ledger', a.family, record[3], 'rows', flush=True)


if __name__ == '__main__':
    main()
