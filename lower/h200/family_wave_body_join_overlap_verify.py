"""Recheck the frozen direct snapshot and exact join overlap."""
import argparse
import json
from pathlib import Path

from extend23 import check
from family_wave_body_multipath import decode
from family_wave_body_pilot_audit import sha, unpack
from model import require


def main():
    p = argparse.ArgumentParser()
    p.add_argument("snapshot", type=Path)
    p.add_argument("joins", nargs="+", type=Path)
    a = p.parse_args()
    report = json.loads((a.snapshot / "report.json").read_text())
    raw = unpack(a.snapshot / "snapshot.tsv.gz")
    require(sha(raw) == report["snapshot_sha256"], "snapshot digest")
    seen = set()
    for line in raw.decode().splitlines():
        key, x, w = line.split()
        state = bytes.fromhex(x)
        require(sha(state) == key and key not in seen, "snapshot key")
        check(state, decode(w))
        seen.add(key)
    require(len(seen) == report["direct_verified"], "snapshot count")
    for directory, expected in zip(a.joins, report["joins"], strict=True):
        raw = unpack(directory / "witnesses.tsv.gz")
        require(sha(raw) == expected["sha256"], "join digest")
        keys = set()
        for line in raw.decode().splitlines():
            key, x, w = line.split()
            state = bytes.fromhex(x)
            require(sha(state) == key and key not in keys, "join key")
            check(state, decode(w))
            keys.add(key)
        require(len(keys) == expected["rows"] and len(keys - seen) == expected["fresh_after_prior"],
                "overlap count")
        seen.update(keys)
    require(len(seen) == report["union"], "union count")
    result = dict(verified_union=len(seen), unknown=report["targets"] - len(seen))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
