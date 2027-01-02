"""Export a legal candidate left uncovered by a *complete* positive search.

An exported candidate is a lead for independent exclusion work. Receipt
counts and missing keys never certify that no shorter word exists.
"""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from audit_rows import extra_rows, physical_maps, physical_play
from cpu_assist import supplied
from model import close_corners, corner_tree, play, require, solved, witness
from pilot_rows import load_rows
from positive import convert, stickers32
from positive_bank import select
from run import parse, read, receipt, validate
from target_ledger import catalogue_bases


def candidate(family, search, pilot=None):
    base = catalogue_bases()[family]
    folder = search / f'axis{family}.23'
    plan = read(folder / 'plan.json')
    validate(plan)
    require(plan['base'] == base and plan['depth'] == 23 and plan['orbit'],
            'wrong target plan')
    expected = {receipt(folder, j).name for j in range(plan['shards'])}
    require({p.name for p in folder.glob('[0-9]*.json')} == expected,
            'search receipts incomplete')
    indices, words = load_rows(folder, base, 23, for_ledger=True)
    require(indices == set(range(plan['shards'])), 'search receipts incomplete')
    keys = set(words)
    body = play(solved, parse(base))[24:]
    if pilot is not None:
        for d in (22, 23):
            path = pilot / f'axis{family}.{d}'
            if (path / 'plan.json').is_file():
                keys.update(load_rows(path, base, d, for_ledger=True)[1])
    bank = select({family}).get(f'data/pilot/axis{family}.tsv')
    if bank:
        keys.update(k for k, _ in extra_rows(bank.decode().splitlines(), body))
    for rows, _ in supplied(folder, family, base):
        keys.update(rows)
    covered = close_corners(base, keys)
    all_keys = {c.hex() for c in corner_tree()}
    require(covered <= all_keys, 'invalid corner')
    missing = sorted(all_keys - covered)
    report = {'family': family, 'plan_sha256': hashlib.sha256(
                  (folder / 'plan.json').read_bytes()).hexdigest(),
              'covered': len(covered), 'uncovered': len(missing),
              'status': 'uncertified_search_lead' if missing else 'positive_coverage',
              'negative_certified': False}
    if missing:
        root = play(solved, parse(base))
        key = root[:24].hex() if root[:24].hex() in missing else missing[0]
        state = bytes.fromhex(key) + body
        path = parse(base) if state == root else witness(parse(base), bytes.fromhex(key))
        require(play(solved, path) == state, 'native legality')
        raw = physical_play(stickers32.SOLVED, path, physical_maps())
        require(convert.project(raw) == state, 'physical legality')
        report.update(state_hex=state.hex(), corner_hex=key, legal_path=path)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('family', type=int)
    p.add_argument('--search', type=Path, required=True, help='directory containing axisN.23')
    p.add_argument('--pilot', type=Path)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    report = candidate(a.family, a.search, a.pilot)
    with a.output.open('x') as f:
        json.dump(report, f, indent=2)
        f.write('\n')
    print(report['status'], report['covered'], 'covered,', report['uncovered'], 'uncovered')


if __name__ == '__main__':
    main()
