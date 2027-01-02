"""Complete pooled ledgers and kernel-check them before publishing a bundle."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / 'lower/h200')]
from model import corner_tree


def main(panel, indices, prefix, workers):
    assert prefix.isalnum() and prefix[0].isalpha() and workers > 0
    out = panel / 'bundle'
    assert not out.exists()
    supp = panel / 'supplemental'
    targets = dict(line.split() for line in (supp / 'targets.tsv').read_text().splitlines())
    words = dict(line.split() for line in (supp / 'prefill.tsv').read_text().splitlines())
    for file in supp.glob('direct-*s.tsv'):
        for key, word in (line.split() for line in file.read_text().splitlines()):
            assert key not in words
            words[key] = word
    assert words.keys() == targets.keys()
    corners = sorted(corner_tree())
    with tempfile.TemporaryDirectory(prefix='fto-pooled-') as temp:
        work = Path(temp)

        def run(n):
            lines = gzip.decompress((panel / 'materialized' / str(n) / 'ledger.txt.gz').read_bytes()).decode().splitlines()
            body = bytes.fromhex(lines[0].split()[1])
            for i, word in enumerate(lines[1:]):
                if word == '?':
                    key = hashlib.sha256(corners[i] + body).hexdigest()
                    lines[i + 1] = words[key]
            assert '?' not in lines
            ledger = work / f'{n}.txt.gz'
            ledger.write_bytes(gzip.compress(('\n'.join(lines) + '\n').encode(), mtime=0))
            dest = work / f'cert{n}'
            subprocess.run(['lake', 'env', 'python3', '-B', '../upper/construct23/external_family.py',
                            str(ledger), f'pool{prefix}{n}', str(dest)], cwd=ROOT / 'lean', check=True)
            return dest

        with ThreadPoolExecutor(max_workers=workers) as pool:
            certs = list(pool.map(run, indices))
        manifest = {}
        out.mkdir()
        for cert in certs:
            entries = json.loads((cert / 'manifest.json').read_text())
            assert not manifest.keys() & entries.keys()
            manifest.update(entries)
            for file in cert.iterdir():
                if file.name != 'manifest.json':
                    shutil.copyfile(file, out / file.name)
        (out / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    print('certified', len(manifest), 'bodies')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('panel', type=Path)
    parser.add_argument('--indices', type=int, nargs='+', required=True)
    parser.add_argument('--prefix', required=True)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    main(args.panel.resolve(), args.indices, args.prefix, args.workers)
