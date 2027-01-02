"""Audit the eight-neighbour frozen native snapshot and its explicit delta."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'lower/h200'))
from model import corner_tree, frames, play, require
from extend23 import check

SHA = {
    'global-extra.tsv': '5b417912f752ef02934ebfeacb2720f8782bef7a37ffcff9a372c70d76ce8dee',
    'global-extra-provenance.json': 'dd7c6864e6196e14ef84d1603689acd273852c6bd5ff8a304378473edfac8bb3',
    'splice-supplement.tsv': '3f909fc943f7797dec83f83fa4f4b9cd15acb6fc56dd348f510e737cba1a0705',
    'panel.txt': '1ab5bffd46f385fc9beb387dcc74dcc600e11144587ae3d7811a97f7cf3353ca',
    'prior.gz': 'd07d47c3214220a8c219eaf46e1226d0c418b04b34793d61ffa5d32459ab1fa1',
    'delta.tsv': 'ab7cdff57f0ecb470bf8b46fee2e7c93a424f8310eb05c747c53a83f00c3209f',
    'remaining.txt': '826c50bbe234c52ce976948ddcd13bea70720fbfcd4d9813b11cee8f078c0eaa',
    'native-before.bin': '386e1e0a14245251c6889200402f178b8609cb026c7b9d8e43e2f50a1f7bdfed',
    'native-after.bin': '8fc028172cbe70fc4ebbd1811e9cf0609c130098e3eb7c37673809ad85e40638',
    'added-15.tsv': '15a92c9898f32132bb29b620784fb79bcbec5892c258e56f55144bc82bf07f7c',
    'left-15.txt': 'd005bc34dffe59983adaab8b37fdbd87be5fd5b408c531483a6320c8331070ee',
}

def digest(b):
    return hashlib.sha256(b).hexdigest()

def unique(lines):
    vals = [bytes.fromhex(x) for x in lines]
    require(len(vals) == len(set(vals)), 'duplicate state')
    require(all(len(x) == 60 for x in vals), 'state size')
    return set(vals)

def audit():
    inp = HERE / 'input'
    for name, sha in SHA.items():
        require(digest((inp/name).read_bytes()) == sha, 'source hash: ' + name)
    panel = [bytes.fromhex(x) for x in (inp/'panel.txt').read_text().splitlines()]
    require(len(panel) == 9 and len({x[24:] for x in panel}) == 9, 'panel bodies')
    body_id = {s[24:]: i for i,s in enumerate(panel)}
    corners = sorted(corner_tree())
    rank = {c:i for i,c in enumerate(corners)}
    require(len(rank) == 11520, 'corner count')
    prior = unique(gzip.decompress((inp/'prior.gz').read_bytes()).decode().splitlines())
    remaining = unique((inp/'left-15.txt').read_text().splitlines())
    words = {}
    for line in (inp/'added-15.tsv').read_text().splitlines():
        raw, w = line.split()
        s = bytes.fromhex(raw)
        require(s not in words, 'duplicate delta')
        word = bytes(int(c,16) for c in w)
        check(s, word)
        words[s] = w
    require(len(prior) == 846 and len(words) == 607 and len(remaining) == 239, 'snapshot counts')
    require(not (set(words) & remaining) and set(words) | remaining == prior, 'partition')
    for s in prior:
        require(s[24:] in body_id and body_id[s[24:]] != 0 and s[:24] in rank, 'panel alignment')
    def key(s):
        return body_id[s[24:]], rank[s[:24]]
    early = {}
    for line in (inp/'delta.tsv').read_text().splitlines():
        raw,w = line.split()
        early[bytes.fromhex(raw)] = w
    mid = unique((inp/'remaining.txt').read_text().splitlines())
    require(len(early)==189 and set(early)<=set(words), 'early subset')
    require(set(early).isdisjoint(mid) and set(early)|mid==prior, 'early partition')
    require(all(words[s]==w for s,w in early.items()), 'early word changed')
    before = (inp/'native-before.bin').read_bytes()
    after = (inp/'native-after.bin').read_bytes()
    require(len(before)==len(after)==9*1440, 'bitmap size')
    def mask(data,i):
        return int.from_bytes(data[i*1440:(i+1)*1440], 'little')
    def present(data,s):
        i,k=key(s)
        return bool((mask(data,i)>>k)&1)
    require(all(not present(before,s) for s in prior), 'prior bitmap')
    require(all(present(after,s) for s in words), 'delta bitmap')
    require(all(not present(after,s) for s in remaining), 'remaining bitmap')
    require(all(mask(before,i)&~mask(after,i)==0 for i in range(9)), 'monotonic bitmap')
    supplement = {}
    for line in (inp/'splice-supplement.tsv').read_text().splitlines():
        j,k,raw,w=line.split()
        s=bytes.fromhex(raw)
        require(s not in supplement and key(s)==(int(j),int(k)), 'supplement rank')
        require(s not in words, 'supplement overlap')
        check(s,[int(c,16) for c in w])
        supplement[s]=w
    require(len(supplement)==5, 'supplement count')
    rows = []
    for i in range(1,9):
        old = [s for s in prior if key(s)[0] == i]
        new = [s for s in words if key(s)[0] == i]
        left = [s for s in remaining if key(s)[0] == i]
        rows.append(dict(panel=i, body_sha256=digest(panel[i][24:]),
                         prior=len(old), resolved=len(new), remaining=len(left),
                         native_present_before=mask(before,i).bit_count(),
                         native_present_after=mask(after,i).bit_count(),
                         unindexed_before_holes=[k for k,c in enumerate(corners)
                             if not (mask(before,i)>>k)&1 and c+panel[i][24:] not in prior],
                         unindexed_after_holes=[k for k,c in enumerate(corners)
                             if not (mask(after,i)>>k)&1 and c+panel[i][24:] not in remaining]))
    report = dict(scope='eight physical bodies; frozen native bitmap plus explicit delta',
                  inputs=SHA, rows=rows, prior=846, delta=607, remaining=239,
                  native_present_before=sum(mask(before,i).bit_count() for i in range(1,9)),
                  native_present_after=sum(mask(after,i).bit_count() for i in range(1,9)),
                  explicit_delta_dual_replayed=607,
                  limitation='Native present bits have no Lean proof from this manifest alone.')
    old_missing = {c+panel[i][24:] for i in range(1,9)
                   for k,c in enumerate(corners) if not (mask(before,i)>>k)&1}
    stage15_missing = old_missing - set(words)
    require(len(old_missing)==851 and len(stage15_missing)==244, 'sparse complement')
    require(set(supplement)<=stage15_missing, 'supplement outside prior holes')
    indexed_missing = stage15_missing - set(supplement)
    require(indexed_missing==remaining and len(indexed_missing)==239, 'supplemented complement')
    extra = {}
    for line in (inp/'global-extra.tsv').read_text().splitlines():
        j,k,raw,w=line.split()
        s=bytes.fromhex(raw)
        require(s not in extra and key(s)==(int(j),int(k)), 'global extra rank')
        check(s,[int(c,16) for c in w])
        extra[s]=w
    require(len(extra)==19 and set(extra)<=indexed_missing, 'global extra overlap')
    lean_missing = indexed_missing - set(extra)
    require(len(lean_missing)==220, 'global extra complement')
    require(sum(not present(after,s) for s in stage15_missing)==240, 'later complement')
    report.update(lean_residual_relative_to_before_mask=len(lean_missing),
                  full_later_native_holes=240, indexed_later_holes=239,
                  later_native_present_without_stage15_export=4,
                  supplemental_splice_words=5,
                  baseline_soundness='Not proved by these files; requires Global physical certificates.',
                  lean_checked_delta=631, global_extra_words=19)
    out = {
        'stage15-residual.tsv': ''.join(
            f'{key(s)[0]}\t{key(s)[1]}\t{s.hex()}\t'
            + ('indexed' if s in remaining else
               'native-only' if present(after,s) else 'unindexed-hole')+'\n'
            for s in sorted(stage15_missing,key=key)),
        'lean-residual.tsv': ''.join(
            f'{key(s)[0]}\t{key(s)[1]}\t{s.hex()}\tindexed\n'
            for s in sorted(lean_missing,key=key)),
        'report.json': json.dumps(report, indent=2, sort_keys=True)+'\n',
        'remaining.tsv': ''.join(f'{key(s)[0]}\t{key(s)[1]}\t{s.hex()}\n'
                                 for s in sorted(remaining,key=key)),
        'resolved.tsv': ''.join(f'{key(s)[0]}\t{key(s)[1]}\t{s.hex()}\t{words[s]}\n'
                                for s in sorted(words,key=key)),
        'prior.tsv': ''.join(f'{key(s)[0]}\t{key(s)[1]}\t{s.hex()}\n'
                             for s in sorted(prior,key=key)),
    }
    return out

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    for name, content in audit().items():
        if a.check:
            require((HERE/name).read_text() == content, 'output mismatch: '+name)
        else:
            (HERE/name).write_text(content)
    print('846 indexed prior = 607 dual-replayed + 239 remaining; see report for unindexed bitmap holes')
