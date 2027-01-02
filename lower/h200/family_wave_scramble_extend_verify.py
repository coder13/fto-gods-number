"""Replay exported short extensions and check canonical uniqueness."""
import argparse
import json
from functools import lru_cache
from pathlib import Path
from time import perf_counter

from extend23 import check
from family_wave_body_multipath import decode
from family_wave_body_pilot_audit import sha, unpack
from global_checker_target_ownership import Canonical
from model import play, require, undo


def main():
    p = argparse.ArgumentParser()
    p.add_argument("snapshot", type=Path)
    p.add_argument("closure", type=Path)
    p.add_argument("directory", type=Path)
    a = p.parse_args()
    t = perf_counter()
    can = Canonical()

    @lru_cache(maxsize=8192)
    def edge_frame(edge):
        probe = bytes(24) + edge + bytes(24)
        values = [bytes(get(probe)).translate(c) for get, c in can.edge]
        best = min(values)
        ids = [i for i, v in enumerate(values) if v == best]
        return ids[0] if len(ids) == 1 else None

    def canonical(x):
        g = edge_frame(x[24:36])
        return can.apply(x, g) if g is not None else can.key(x)[0]

    sources = {}
    for directory, filename in ((a.snapshot, "verified.tsv.gz"), (a.closure, "added.tsv.gz")):
        raw = unpack(directory / filename)
        report = json.loads((directory / "report.json").read_text())
        require(sha(raw) == report["verified_sha256" if directory == a.snapshot else "added_sha256"],
                "source digest")
        for line in raw.decode().splitlines():
            fields = line.split()
            x, w = fields[1:3] if directory == a.snapshot else fields[:2]
            sources[(x, w)] = None
    report = json.loads((a.directory / "report.json").read_text())
    raw = unpack(a.directory / "witnesses.tsv.gz")
    require(sha(raw) == report["witnesses_sha256"], "export digest")
    keys = set()
    for line in raw.decode().splitlines():
        key, x, w, sx, sw, extension = line.split("\t")
        require((sx, sw) in sources, "source membership")
        key, x, sx = map(bytes.fromhex, (key, x, sx))
        ext = decode(extension)
        require(len(ext) in (1, 2), "extension length")
        require(decode(w) == tuple(undo(ext)) + decode(sw), "solution provenance")
        require(play(sx, ext) == x and check(x, decode(w)) == check(sx, decode(sw)), "dual replay")
        require(canonical(x) == key and key not in keys, "canonical uniqueness")
        keys.add(key)
    require(len(keys) == sum(r["new"] for r in report["depths"].values()), "count")
    print(json.dumps(dict(verified=len(keys), seconds=perf_counter()-t), indent=2))


if __name__ == "__main__":
    main()
