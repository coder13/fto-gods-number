"""Emit a Lean kernel replay of the positive shortlex-neighbor witnesses."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from family_wave_rewrite import certificate
from model import require
from shortlex_neighbor_pilot import decode

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('snapshot', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    report = json.loads((a.snapshot / 'report.json').read_text())
    data = gzip.decompress((a.snapshot / 'witnesses.tsv.gz').read_bytes())
    require(hashlib.sha256(data).hexdigest() == report['witness_sha256'], 'digest')
    answers = {}
    for line in data.decode().splitlines():
        _, state, moves, _, _ = line.split()
        state = bytes.fromhex(state)
        require(state not in answers, 'duplicate state')
        answers[state] = decode(moves)
    require(len(answers) == report['additional_dual_replayed'], 'count')
    src = """import Fto.Sliced
namespace Fto.Examples.ShortlexNeighborPilot
open Sliced
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
"""
    ordered = sorted(answers)
    for n, start in enumerate(range(0, len(ordered), 112)):
        subset = {x: answers[x] for x in ordered[start:start+112]}
        src += certificate('part' + str(n), subset, 23)
    src += 'end Fto.Examples.ShortlexNeighborPilot\n'
    with a.output.open('x') as f:
        f.write(src)

if __name__ == '__main__':
    main()
