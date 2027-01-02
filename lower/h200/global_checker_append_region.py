"""Test a disjoint multi-body extension by appending one fixed edge fixer."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import time

from family_wave_mixed_incidence_verify import AS, BS
from global_checker_center_kernel import word
from model import identity, moves, play, require, solved, undo
from extend23 import check

HERE = Path(__file__).resolve().parent
BANK = HERE/"results/nested-factors-v1/banks-ab.json.gz"
R = [0, 1, 8, 9]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--centers", type=Path, required=True)
    ap.add_argument("--shards", type=Path, required=True)
    ap.add_argument("--codec", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    require(not a.output.exists(), "fresh output")
    start = time.perf_counter()
    rp = play(identity, R)
    require(rp[24:36] == identity[24:36] and len(R) == 4, "edge fixer")
    sites = tuple(AS) + tuple(BS)
    rs = bytes((tuple(AS).index(rp[i]) if i in AS else
                12 + tuple(BS).index(rp[i])) for i in sites)
    with tempfile.TemporaryDirectory(prefix="fto-append-region-") as tmp:
        d = Path(tmp); exe = d/"append"; meta = d/"meta"; samples = d/"samples"
        meta.write_bytes(bytes([len(R)]) + bytes(R) + rs)
        subprocess.run(["c++", "-O3", "-std=c++17", str(HERE/"global_checker_append_region.cpp"),
                        "-o", str(exe)], check=True)
        result = json.loads(subprocess.check_output(
            [exe, a.codec, a.centers, a.shards, meta, samples], text=True))
        bank = json.loads(gzip.decompress(BANK.read_bytes()))["corner"]
        # Reconstruct the labelled corner codec independently in Python.
        pad = bytes(232)
        group = [identity[:24]]; index = {group[0]: 0}
        for p in group:
            for m in moves:
                q = m[:24].translate(p + pad)
                if q not in index:
                    index[q] = len(group); group.append(q)
        labels = [sorted({solved[i] for i in p}) for p in (AS, BS)]
        def center(s):
            return sum(labels[j].index(s[i]) << (2*(12*j+k))
                       for j,p in enumerate((AS,BS)) for k,i in enumerate(p))
        checked = 0
        with samples.open("rb") as f:
            while row := f.read(32):
                require(len(row) == 32, "sample row")
                z, zz, u, v, du, dv, k, h, cost, old = struct.unpack("<QQIIBBHHBB", row)
                kw = [int(c,16) for c in bank[k]["scramble"]]
                w = kw + word(u,du) + undo(word(v,dv)) + R
                s = play(solved,w)
                require(center(s) == zz and s[24:36] == solved[24:36] and
                        bytes(s[i] for i in range(24)) ==
                        bytes(solved[group[h][i]] for i in range(24)) and
                        len(w) == cost < old, "sample witness")
                # Replay both the native and independent 72-sticker model.
                check(s, undo(w), len(w))
                checked += 1
        require(checked == result["samples"], "sample count")
    edge = json.loads((HERE/"results/nested-factors-v1/edge-hist.json").read_text())["histogram"]
    gain = sum(n * result["gain_by_inner_budget"][23-d] for d,n in enumerate(edge) if d <= 23)
    result.update(fixed_frame_additional=gain, dual_replayed_examples=checked,
                  appended_scramble="".join(format(m,"x") for m in R),
                  source_selection="mix(center_key) mod 65536 = 0 in frozen B shards",
                  scope="Exact marginal vs frozen A+all selected B words and 225 corner "
                        "paths, using the same outer edge representative. Only B source "
                        "keys in the deterministic slice are extended. No symmetry union.",
                  seconds=round(time.perf_counter()-start,3))
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
