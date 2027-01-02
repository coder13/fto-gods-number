"""Prepare a bounded residual panel from pooled and short-entrance offers."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
TOP = HERE.parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(TOP), str(ROOT / 'lower/h200')]
from model import corner_tree


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main(screen, known, reuse, output, indices, cutoff):
    output.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(screen, output / 'screen.json')
    shutil.copyfile(known, output / 'known.json')
    subprocess.run([sys.executable, '-B', str(HERE / 'materialize_two_entry.py'),
                    str(screen), str(output / 'materialized'), *map(str, indices)], check=True)
    corners = sorted(corner_tree())
    states = {}
    for n in indices:
        folder = output / 'materialized' / str(n)
        origins = folder / 'origins.json'
        origins.with_suffix('.json.gz').write_bytes(gzip.compress(origins.read_bytes(), mtime=0))
        origins.unlink()
        lines = gzip.decompress((folder / 'ledger.txt.gz').read_bytes()).decode().splitlines()
        body = bytes.fromhex(lines[0].split()[1])
        for i, word in enumerate(lines[1:]):
            if word == '?':
                state = corners[i] + body
                states[sha(state)] = state.hex()
    panel = output / 'supplemental'
    panel.mkdir()
    raw = ''.join(f'{k}\t{v}\n' for k, v in sorted(states.items())).encode()
    (panel / 'targets.tsv').write_bytes(raw)
    (panel / 'plan.json').write_text(json.dumps(dict(round=cutoff, targets_sha256=sha(raw))))
    offered = dict(line.split() for line in (reuse / 'prefill-indexed.tsv').read_text().splitlines())
    provenance = json.loads((reuse / 'prefill-indexed-provenance.json').read_text())
    found = sorted(states.keys() & offered.keys())
    (panel / 'prefill.tsv').write_text(''.join(f'{k}\t{offered[k]}\n' for k in found))
    (panel / 'prefill-provenance.json').write_text(json.dumps({k: provenance[k] for k in found}, indent=2) + '\n')
    print('residuals', len(states), 'reused', len(found), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('screen', 'known', 'reuse', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--indices', type=int, nargs='+', required=True)
    parser.add_argument('--cutoff', type=int, required=True)
    args = parser.parse_args()
    main(args.screen.resolve(), args.known.resolve(), args.reuse.resolve(), args.output.resolve(),
         args.indices, args.cutoff)
