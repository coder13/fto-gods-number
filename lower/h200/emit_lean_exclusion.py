"""Emit an unfiltered, kernel-checked reference exclusion for a legal state.

The generated proof evaluates the complete normal-word tree in Lean.
At depth 23 this is generally far too expensive. A scalable proof needs
separately certified pruning and/or symmetry trees.
"""
import argparse
import json
from pathlib import Path
import re

from model import play, require, solved
from run import parse


def emit(path, state, depth, name):
    require(re.fullmatch(r'[A-Za-z][A-Za-z0-9]*', name), 'invalid namespace')
    require(type(depth) is int and depth >= 0, 'invalid depth')
    require(all(type(m) is int and 0 <= m < 16 for m in path), 'invalid move')
    require(len(state) == 60 and play(solved, path) == state, 'illegal state')
    word = '[' + ','.join(map(str, path)) + ']'
    return f"""import Fto.Lower.Check
import Fto.DiameterCertificate

-- Reference proof. Evaluation of the unfiltered tree may be prohibitive.
namespace Fto.Examples.{name}
open Fto.Lower
set_option maxRecDepth 30000
set_option maxHeartbeats 1000000000

def candidate : State := readSite 0x{int.from_bytes(state, 'little'):x}
def legalPath : List Move := {word}
def pass (_ : Nat) (_ : State) := true
def out (k : State) := !(DiameterCertificate.same k (corners candidate))

theorem legal_candidate : legal candidate :=
  DiameterCertificate.legal_by_path candidate legalPath (by decide +kernel)

theorem excluded : ¬ within candidate {depth} := by
  have safe : Safe (fun n b => pass n b = true) := fun _ _ => rfl
  have checked : audit pass out {depth} (body candidate) [] = true := by decide +kernel
  have missing : out (corners candidate) = false := by decide +kernel
  intro h
  have hit := tree_complete safe (audit_sound checked) ((batch_iff rfl {depth}).mp h)
  exact Bool.false_ne_true (missing.symm.trans hit)

theorem lower_bound : ¬ upper {depth} :=
  fun h => excluded (h candidate legal_candidate)

#print axioms legal_candidate
#print axioms excluded
#print axioms lower_bound
end Fto.Examples.{name}
"""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('packet', type=Path, help='uncertified candidate JSON')
    p.add_argument('--depth', type=int, default=23)
    p.add_argument('--namespace', required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    packet = json.loads(a.packet.read_text())
    source = emit(packet['legal_path'], bytes.fromhex(packet['state_hex']),
                  a.depth, a.namespace)
    with a.output.open('x') as f:
        f.write(source)
    print('Emitted reference proof. The Lean build must succeed to certify it.')


if __name__ == '__main__':
    main()
