"""Import a full-body ledger with independent replay and a regenerated Lean proof."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / 'lower/h200')]
from ledger import verify
from model import solved, frames, play, corner_tree
from run import parse
from emit_lean_family import packed


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source(name, raw, body):
    paths = [parse(line) for line in raw.decode().splitlines()[1:]]
    goals = packed(frames.index(play(c + body, w))
                   for c, w in zip(sorted(corner_tree()), paths, strict=True))
    cols = ',\n'.join(packed(v) for v in zip(
        *(bytes(w).ljust(23, b'\xff') for w in paths), strict=True))
    ns = 'Construct23Family' + name
    return f'''import Fto.Lower.GlobalRadius
namespace Fto.Examples.{ns}
open Lower
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def base : State := readSite {packed(solved[:24] + body)}
def goals : Nat := {goals}
def turns : List Nat := [{cols}]
theorem valid : Sliced.good ⟨11520, GlobalFamily.rows base, goals, turns⟩ = true :=
  by decide +kernel
theorem family {{s t : State}} (hs : legal s) (orbit : Orbit.From (· = base) t)
    (hb : Fibre.sameBase s t) : within s 23 :=
  GlobalRadius.cover (n:=23) (r:=0) base (by decide +kernel) goals turns valid (by decide)
    hs ⟨[],t,by decide,orbit,hb⟩
#print axioms family
end Fto.Examples.{ns}
'''


def materialize(compressed, name):
    assert name.isalnum() and name[0].isalpha()
    _, fingerprint, body_hex, count, maximum, at23, _ = verify(name, compressed)
    body = bytes.fromhex(body_hex)
    lean = source(name, gzip.decompress(compressed), body).encode()
    return fingerprint, body_hex, count, maximum, at23, lean


def lean_check(name, lean):
    ns = 'Fto.Examples.Construct23Family' + name
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'Family.lean'
        path.write_bytes(lean)
        result = subprocess.run(['lean', '-j1', str(path)], cwd=ROOT / 'lean',
                                capture_output=True, text=True)
        expected = f"'{ns}.family' depends on axioms: [propext, Classical.choice, Quot.sound]"
        assert result.returncode == 0 and ' '.join((result.stdout + result.stderr).split()) == expected, result.stdout + result.stderr


def main(ledger, name, out):
    compressed = ledger.read_bytes()
    fingerprint, body_hex, count, maximum, at23, lean = materialize(compressed, name)
    lean_check(name, lean)
    out.mkdir(parents=True, exist_ok=False)
    (out / f'{name}.txt.gz').write_bytes(compressed)
    (out / f'Family{name}.lean.gz').write_bytes(gzip.compress(lean, mtime=0))
    manifest = {name: dict(body=body_hex, ledger_sha256=sha(gzip.decompress(compressed)),
                          lean_sha256=sha(lean), rows=count, max_length=maximum, at_23=at23)}
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    print('verified', name, fingerprint, count, maximum, at23, flush=True)


def check_bundle(bundle):
    manifest = json.loads((bundle / 'manifest.json').read_text())
    for name, rec in manifest.items():
        compressed = (bundle / f'{name}.txt.gz').read_bytes()
        _, body, count, maximum, at23, lean = materialize(compressed, name)
        assert rec == dict(body=body, ledger_sha256=sha(gzip.decompress(compressed)),
                           lean_sha256=sha(lean), rows=count, max_length=maximum, at_23=at23)
        assert gzip.decompress((bundle / f'Family{name}.lean.gz').read_bytes()) == lean
        lean_check(name, lean)
        print('verified', name, count, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('ledger', type=Path)
    parser.add_argument('name', nargs='?')
    parser.add_argument('output', type=Path, nargs='?')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.check:
        assert args.name is None and args.output is None
        check_bundle(args.ledger.resolve())
    else:
        assert args.name and args.output
        main(args.ledger.resolve(), args.name, args.output.resolve())
