"""Import only explicit positive solutions from a previous GPU screen."""
from model import require, play, solved
from run import read, parse, check_receipt, prefix_count, receipt, encode, sha


def load_rows(folder, base, depth=22, *, checked=None, sizes=None, for_ledger=False):
    # The suffix radius, engine and batch may differ between machines.
    # Never credit an absence or a completed shard to the new search.
    check = check_receipt
    if for_ledger:
        require(checked is None and sizes is None, 'ledger cannot supply restart or scheduling data')
        from target_stream import positive_hits
        check = positive_hits
    plan = read(folder/'plan.json')
    require(plan['base'] == base and plan['depth'] == depth and depth in (22,23)
            and plan['split'] == 4
            and plan['orbit'] and not plan['pair']
            and plan['shards'] == prefix_count(plan), 'incompatible pilot')
    root = play(solved, parse(base))
    indices, words = set(), {}
    for path in sorted(folder.glob('[0-9]*.json')):
        i = int(path.stem)
        require(0 <= i < plan['shards'] and i not in indices, 'pilot shard')
        indices.add(i)
        record = read(path)
        hits = check(plan, i, record, root)
        if checked is not None:
            require(path == receipt(folder,i) and not path.is_symlink(), 'noncanonical checkpoint')
            checked[i] = sha(encode(record))
        if sizes is not None:
            sizes[i] = len(hits)
        for corner, (_, raw) in hits.items():
            # Both checkers already validated the full word. Decode only
            # improvements, preserving the first shard on a length tie.
            length = 0 if raw == '-' else len(raw)
            if corner not in words or length < len(words[corner]):
                words[corner] = parse(raw)
    return indices, words


def resume_hits(path, fingerprint):
    # Only the current depth-23 checkpoint directory supplies these
    # fingerprints. Never use pilot or previous-depth shards as coverage.
    record = read(path)
    require(not path.is_symlink() and sha(encode(record)) == fingerprint,
            'changed checkpoint')
    return record['hits']
