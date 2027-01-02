"""Probe a provided development TSV with the two frozen physical head tables.

No symmetry transport is attempted. A positive is a replayed complete word.
The input format is id, 60-byte state hex, edge stabilizer, edge depth.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from corner_prefix_supply import HERE, solved, play, packed, score
from physical_tail_match import Shell


def load_heads(path):
    heads = {}
    for line in path.read_text().splitlines():
        sc, text = line.split()
        w = tuple(int(c,16) for c in text)
        assert packed(score(play(solved,w))) == int(sc)
        assert int(sc) not in heads
        heads[int(sc)] = w
    return heads


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--targets', type=Path, required=True)
    ap.add_argument('--witnesses', type=Path, required=True)
    args = ap.parse_args()
    tables = [('interleaved',load_heads(HERE/'corner_interleaved_heads.tsv')),
              ('multi_segment',load_heads(HERE/'multi_segment_heads.tsv'))]
    shell = Shell()
    counts = Counter()
    strata = {}
    with args.witnesses.open('w') as out:
        for line in args.targets.read_text().splitlines():
            ident, hx, stab, depth = line.split()
            target = bytes.fromhex(hx)
            assert len(target) == 60
            counts['targets'] += 1
            key = packed(score(target))
            stratum = strata.setdefault((int(stab),int(depth)),Counter())
            stratum['targets'] += 1
            for name, heads in tables:
                head = heads.get(key)
                if head is None:
                    continue
                counts[name+'_score_hits'] += 1
                stratum[name+'_score_hits'] += 1
                src = play(solved,head)
                tail = shell.match(src,target, min(11,23-len(head)))
                if tail is None:
                    continue
                word = head + tail
                assert len(word) <= 23 and play(solved,word) == target
                counts[name+'_verified'] += 1
                stratum[name+'_verified'] += 1
                out.write(ident+'\t'+name+'\t'+''.join(format(m,'x') for m in word)+'\n')
                break
    print(json.dumps({'input_sha256':sha256(args.targets.read_bytes()).hexdigest(),
        'counts':dict(counts),
        'strata':{f'{a}/{b}':dict(v) for (a,b),v in sorted(strata.items())},
        'scope':'fixed-frame selected heads and final A tails; first verified owner only; '
                'no global or holdout inference'},indent=2))


if __name__ == '__main__':
    main()
