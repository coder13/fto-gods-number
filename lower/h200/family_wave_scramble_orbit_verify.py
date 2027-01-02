"""Independently replay exported cyclic/inverse scramble provenance."""
import argparse
import json
from collections import Counter
from pathlib import Path
from time import perf_counter

from extend23 import check
from family_wave_body_multipath import decode
from family_wave_body_pilot_audit import sha, unpack
from global_checker_target_ownership import Canonical
from model import play, require, undo


def main():
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    a = p.parse_args()
    t = perf_counter()
    report = json.loads((a.directory / "report.json").read_text())
    raw = unpack(a.directory / "witnesses.tsv.gz")
    require(sha(raw) == report["witnesses_sha256"], "witness digest")
    can = Canonical()
    keys = set()
    counts = Counter()
    for line in raw.decode().splitlines():
        key, x, w, source, sw, mode, offset = line.split("\t")
        key, x, source = map(bytes.fromhex, (key, x, source))
        require(key not in keys, "duplicate canonical key")
        require(mode in ("original", "inverse", "rotation", "inverse_rotation"), "mode")
        goal = check(source, decode(sw))
        path = tuple(undo(decode(sw)))
        if "inverse" in mode:
            path = tuple(undo(path))
        offset = int(offset)
        require(0 <= offset < len(path) and ("rotation" in mode or offset == 0),
                "rotation offset")
        path = path[offset:] + path[:offset]
        require(play(goal, path) == x and tuple(undo(decode(w))) == path, "provenance")
        require(check(x, decode(w)) == goal and can.key(x)[0] == key, "dual replay or key")
        keys.add(key)
        counts[mode] += 1
    require(len(keys) == report["canonical_total"], "count")
    print(json.dumps(dict(verified=len(keys), by_mode=dict(counts),
                          seconds=perf_counter()-t), indent=2))


if __name__ == "__main__":
    main()
