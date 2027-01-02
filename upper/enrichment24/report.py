"""Replay the recorded pilot, compute paired contrasts and rebuild the handoff."""
from collections import Counter, defaultdict
from hashlib import sha256
from random import Random
import argparse
import json

from sample import (OUT, canonical, fmt, notation, physical_maps, physical_play, play,
                    replay, require, solved, stickers32, turn, undo, convert)
from trial import STAGES, agenda, read, sample


def rollup(ids, history):
    attempts = [a for i in ids for a in history[i]]
    latest = [history[i][-1] for i in ids]
    seconds = sum(a['seconds'] for a in attempts)
    live = [i for i in ids if history[i][-1]['status'] == 'timeout']
    leads = sum(any(a['turns'] == 24 for a in history[i]) for i in live)
    return dict(n=len(ids), open=len(live), open_with_24=leads,
                leads_per_search_hour=round(leads * 3600 / seconds, 2),
                elapsed=round(seconds, 6), nodes=sum(a['nodes'] for a in attempts),
                short_lengths=dict(sorted(Counter(a['turns'] for a in latest
                                                  if a['status'] == 'short').items())))


def paired(rows, history):
    pairs = defaultdict(dict)
    for r in rows:
        pairs[r['pair']][r['arm']] = r
    groups = defaultdict(list)
    only_h = only_c = 0
    for name in sorted(pairs):
        pair = pairs[name]
        h, c = pair['H'], pair['C']
        require(h['edge'] == c['edge'] and h['slot'] == c['slot'], 'pair mismatch')
        case, ctrl = (history[r['id']] for r in (h, c))
        diff = int(case[-1]['status'] == 'timeout') - int(ctrl[-1]['status'] == 'timeout')
        seconds = sum(a['seconds'] for a in case) - sum(a['seconds'] for a in ctrl)
        only_h += diff == 1
        only_c += diff == -1
        # Edge families for M. Resample entire projected slots together for P.
        key = h['edge'] if h['source'] == 31 else h['slot']
        groups[key].append((diff, seconds))
    block = [(len(v), sum(t[0] for t in v), sum(t[1] for t in v)) for v in groups.values()]
    def mean(sample):
        n, d, t = map(sum, zip(*sample))
        return (round(100 * d/n, 3), round(t/n, 4))
    rng = Random(24)
    draws = [mean(rng.choices(block, k=len(block))) for _ in range(10000)]
    def interval(j):
        values = sorted(d[j] for d in draws)
        # Degenerate resampling cannot measure uncertainty on an empty tail.
        return None if values[0] == values[-1] else [values[249], values[9749]]
    pp, sec = mean(block)
    return dict(clusters=len(block), pairs=len(pairs), only_H=only_h, only_C=only_c,
                open_pp=pp, open_boot95=interval(0), seconds_per_pair=sec,
                seconds_boot95=interval(1))


def path24(r, word, short):
    """Return a 24-turn scramble in the original orbit and its shorter refutation."""
    moves = turn(word)
    u = undo(moves)
    x = play(solved, u)
    s = physical_play(stickers32.SOLVED, u, physical_maps())
    require(len(u) == 24 and x == convert.project(s) and canonical(x) == r['orbit'],
            'different 24-turn target')
    replay(s, moves)
    replay(s, turn(short))
    return [r['id'], x.hex(), fmt(u), notation(u), word, short]


def compute():
    rows = sample()
    agenda_rows = rows
    history = {r['id']: [] for r in rows}
    summary = {}
    for name, limit in STAGES:
        path = OUT / (name + '.tsv')
        stats = read(agenda_rows, path, limit)
        for i, a in stats.items():
            history[i].append(a)
        agenda_rows = agenda(agenda_rows, stats)
        record = dict(attempted=len(stats), unresolved=len(agenda_rows),
                      raw_sha256=sha256(path.read_bytes().replace(b'\t-\n', b'\t\n')).hexdigest(),
                      elapsed=round(sum(a['seconds'] for a in stats.values()), 6))
        for src in [31, 32]:
            for fold in ('development', 'holdout'):
                group = [r for r in rows if (r['source'], r['fold']) == (src, fold)]
                report = {arm: rollup([r['id'] for r in group if r['arm']==arm], history)
                          for arm in ('H','C')}
                if fold == 'holdout':
                    report['paired'] = paired(group, history)
                record[f'{src}_{fold}'] = report
        summary[name] = record

    # A claim about all 128 requires a *positive* answer on every original case.
    require(not agenda_rows, 'open targets remain')
    targets, answers = [], []
    details = [['id','source','fold','arm','edge','slot','scramble','solution',
                'turns','last_stage','search_seconds','nodes']]
    paths = [['id','target_hex','scramble_hex','scramble_24','inverse_24','short_answer']]
    cases = {}
    for r in rows:
        i = r['id']
        attempts = history[i]
        final = attempts[-1]
        short = final['word']
        require(0 < len(turn(short)) <= 23, 'not a short witness')
        targets.append([i, r['state'], r['scramble']])
        answers.append([i, r['state'], fmt(turn(short))])
        details.append([i, r['source'], r['fold'], r['arm'], r['edge'],
                        '-' if r['slot'] is None else r['slot'], r['scramble_faces'], short,
                        final['turns'], STAGES[len(attempts)-1][0],
                        format(sum(a['seconds'] for a in attempts), '.9f'),
                        sum(a['nodes'] for a in attempts)])
        # Prefer the 3 s witness on survivors of that screen, matching the exact probe.
        options = [a for a in attempts if a['turns']==24]
        if options:
            a = next((a for a in options if a['limit_ms']==3000), options[0])
            entry = path24(r, a['word'], short)
            paths.append(entry)
            if len(attempts) == len(STAGES):
                cases['cases/' + i + '.tsv'] = [entry[:3]]
    summary['combined'] = rollup(list(history), history)
    summary['paths24'] = len(paths)-1
    outputs = {'targets.tsv': targets, 'answers.tsv': answers, 'pending.tsv': [],
               'positions.tsv': details, 'retired24.tsv': paths, **cases}
    files = {name: ''.join('\t'.join(map(str, row))+'\n' for row in table)
             for name,table in outputs.items()}
    files['summary.json'] = json.dumps(summary, indent=2, sort_keys=True)+'\n'
    return files, summary


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true',help='create missing reports once')
    a = p.parse_args()
    files, summary = compute()
    for name, data in files.items():
        path = OUT / name
        if a.write and not path.exists():
            path.parent.mkdir(exist_ok=True)
            path.write_text(data)
        require(path.read_text() == data, 'stale evidence '+name)
    print(summary['combined'])
    for name,_ in STAGES:
        for source in ('31_holdout','32_holdout'):
            print(name,source,summary[name][source]['paired'])
