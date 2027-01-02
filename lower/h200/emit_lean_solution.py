"""Emit a kernel-checkable Lean certificate for one supplied family row.

The result proves legality and an upper bound for that one position. It does
not prove optimality, a lower bound or a global upper bound.
"""
import argparse
import gzip
import hashlib
from pathlib import Path
import re

from model import corner_tree, frames, play, require, solved, witness
from run import parse
from target_ledger import catalogue_bases, verify_family


def emit(family, data, row, namespace):
    require(re.fullmatch(r'[A-Za-z][A-Za-z0-9]*', namespace), 'invalid namespace')
    verify_family(family, data)
    lines = gzip.decompress(data).decode().splitlines()
    require(0 <= row < 11520, 'invalid row')
    body = bytes.fromhex(lines[0].split()[1])
    corner = sorted(corner_tree())[row]
    state = corner + body
    base = parse(catalogue_bases()[family])
    path = witness(base, corner)
    word = parse(lines[row + 1])
    require(play(solved, path) == state, 'legal path')
    frame = frames.index(play(state, word))
    packed = int.from_bytes(state, 'little')
    show = lambda w: '[' + ','.join(map(str, w)) + ']'
    return f"""import Fto.DiameterCertificate

-- Source family {family}, row {row}, SHA-256 {hashlib.sha256(data).hexdigest()}.
-- This certificate establishes a solution, without asserting optimality.
namespace Fto.Examples.{namespace}
open DiameterCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def candidate : State := readSite 0x{packed:x}
def path : List Move := {show(path)}
def solution : List Move := {show(word)}

theorem legal_candidate : legal candidate :=
  legal_by_path candidate path (by decide +kernel)

theorem solved_candidate : within candidate 23 :=
  within_by_word candidate solution {frame} 23 (by decide +kernel) (by decide +kernel)

theorem solved_supplied : within candidate {len(word)} :=
  within_by_word candidate solution {frame} {len(word)} (by decide +kernel) (by decide +kernel)

#print axioms legal_candidate
#print axioms solved_candidate
#print axioms solved_supplied
end Fto.Examples.{namespace}
"""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('family', type=int)
    p.add_argument('ledger', type=Path)
    p.add_argument('--row', type=int, required=True)
    p.add_argument('--namespace', required=True)
    a = p.parse_args()
    print(emit(a.family, a.ledger.read_bytes(), a.row, a.namespace), end='')


if __name__ == '__main__':
    main()
