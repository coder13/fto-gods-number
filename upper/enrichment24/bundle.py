"""Write a portable replay kit. No binaries or pruning tables are required."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import sys

from sample import ROOT, U, HASHES

def bundle(destination):
    here = Path(__file__).resolve().parent
    paths = {here / name for name in ['README.md','Cargo.lock','Cargo.toml','probe.rs',
                                      'certificate.py','Pilot24.lean','sample.py','trial.py',
                                      'report.py','bundle.py']}
    paths.update(here / 'results' / name for name in [
        'targets.tsv','answers.tsv','positions.tsv','retired24.tsv','pending.tsv','sample.jsonl',
        'primary.tsv','retry.tsv','follow.tsv','confirm.tsv','summary.json',
        'cases/P08H.tsv','cases/P27H.tsv'])
    paths.update(here / 'results/join-P08H' / n for n in [
        'candidate','buckets.tsv','case.tsv','run.log','run.exit','run.err','receipt.json'])
    paths.update(U / n for n in HASHES)
    paths.update(ROOT / 'lean' / name for name in ['lean-toolchain','lakefile.toml','lake-manifest.json'])
    paths.update(ROOT / 'lean/Fto' / (n+'.lean') for n in
                 ('Data','Generators','Replay','Model','Orbit','Sliced'))
    paths.update(ROOT / 'upper' / (n+'.py') for n in ('convert','stickers32','sliced'))
    paths.update(ROOT / 'lower/h200' / (n+'.py') for n in
                 ('model','run','symmetric','compare','screen','positive','audit_rows'))
    sums = []
    with ZipFile(destination,'x',compression=ZIP_DEFLATED) as z:
        for p in sorted(paths):
            name = p.relative_to(ROOT).as_posix()
            data = p.read_bytes()
            z.writestr(name, data)
            sums.append(f'{sha256(data).hexdigest()}  {name}\n')
        z.writestr('SHA256SUMS',''.join(sums))

if __name__ == '__main__':
    bundle(sys.argv[1])
