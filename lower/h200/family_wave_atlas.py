"""Reproduce the two checkerboard tests from the materialized orbit_feed archive."""
import argparse
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import subprocess
import gzip
from model import corner_tree,group_actions,moves,rotations,solved,require
from global_inverse import feed
from ledger import verify
from neighbor_seeds import canonical
from orbit_feed import generate

HERE=Path(__file__).resolve().parent
R=HERE/'results'


def keys(path):
    lines=path.read_text().splitlines()
    ids={line.split()[0] for line in lines}
    require(len(ids)==len(lines),'duplicate output')
    return ids


def run(folder,archive):
    folder.mkdir(parents=True)
    for short in ('atlas','cross'):
        subprocess.run(['c++','-std=c++17','-O3','-march=native',HERE/f'family_wave_{short}.cpp',
                        '-o',folder/short],check=True)
    t=perf_counter()
    raw=solved+b''.join(moves+rotations+sorted(corner_tree()))+b''.join(p+c for p,c in group_actions())
    if archive is None:
        archive=folder/'feed'
        generate(archive)
    if (archive/'feed.tsv').exists():
        feed(archive,folder)
        (folder/'bodies').write_text(''.join(l.split()[2]+'\n' for l in
                (archive/'feed.tsv').read_text().splitlines()[1:]))
        archive=folder
    for name,digest in [('bodies','b29c3249be580ad15616777b666d21a4df9efaad9939c33620e73a8f81977198'),
                        ('complete.txt','3949cc0f2a149bb9b4b10972f609d722e170dad4387faca8361810dd068076c7')]:
        h=sha256()
        with (archive/name).open('rb') as f:
            for buf in iter(lambda:f.read(1<<20),b''):h.update(buf)
        require(h.hexdigest()==digest,name)
    prior=keys(R/'global-return-completed.tsv')|keys(R/'family-wave/seams-additional.txt')
    original={l.split()[0] for l in (R/'global-return-completed.tsv').read_text().splitlines()
              if l.endswith('\toriginal')}
    require(len(original)==1448 and len(prior)==3213,'prior snapshots')
    for name,ids in [('original',original),('prior',prior)]:
        (folder/name).write_text(''.join(k+'\n' for k in sorted(ids)))
    print('preparation and checksums seconds',perf_counter()-t,flush=True)

    def test(binary,*args):
        result=subprocess.check_output([folder/binary,archive/'bodies',archive/'complete.txt',*args],
                                        cwd=folder,input=raw).decode()
        print(result,flush=True)
        return result
    report=test('atlas','64','single')+test('atlas','128','filtered','prior')
    hits=keys(folder/'single-hits.tsv')
    require(len(hits)==210 and hits.isdisjoint(original) and hits<=prior,'single control')
    require(keys(folder/'filtered-hits.tsv')==hits-prior,'early exclusion')
    report+=test('cross','original','paired')
    rows=(folder/'paired.tsv').read_text().splitlines()
    require(len(keys(folder/'paired.tsv'))==11580,'intersection count')
    pairs={l.split()[0] for l in rows if l.split()[4]=='-1'}
    require(len(pairs)==2 and pairs<=hits,'two-class control')
    for key in sorted(pairs):
        raw_ledger=(folder/f'paired-{key}.txt').read_bytes()
        check=verify(-1,gzip.compress(raw_ledger,mtime=0))
        require(canonical(bytes.fromhex(check[2]))[0].hex()==key,'ledger alignment')
        report+=f'{key} {check[3]} {check[4]} {sha256(raw_ledger).hexdigest()}\n'
    (folder/'summary.txt').write_text(report)
    print('two-model checks passed. Extra complete families beyond snapshot',len((hits|pairs)-prior))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path,help='new output directory')
    p.add_argument('--archive',type=Path,help='orbit_feed directory or cached bodies and complete.txt')
    args=p.parse_args()
    run(args.folder.resolve(),args.archive.resolve() if args.archive else None)
