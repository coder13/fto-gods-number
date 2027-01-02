"""Freeze completed direct-solver rows and audit join novelty against them."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from extend23 import check
from family_wave_body_multipath import decode, write_rows
from family_wave_body_pilot_audit import sha, unpack
from model import require


def complete_lines(raw):
    return raw[:raw.rfind(b"\n") + 1] if b"\n" in raw else b""


def main():
    p = argparse.ArgumentParser()
    p.add_argument("direct", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("joins", type=Path, nargs="+")
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    t = perf_counter()
    captured = datetime.now(timezone.utc).isoformat()
    files = {n: complete_lines((a.direct / n).read_bytes())
             for n in ("targets.tsv", "reused.tsv", "words.tsv")}
    targets = {}
    for l in files["targets.tsv"].decode().splitlines():
        key, x = l.split()
        state = bytes.fromhex(x)
        require(sha(state) == key and key not in targets, "target key")
        targets[key] = state
    proven = {}
    for name in ("reused.tsv", "words.tsv"):
        for l in files[name].decode().splitlines():
            key, w = l.split()
            require(key in targets, "direct key")
            check(targets[key], decode(w))
            if key not in proven or (len(w), w) < (len(proven[key]), proven[key]):
                proven[key] = w
    write_rows(a.output / "snapshot.tsv.gz",
               ("\t".join((k, targets[k].hex(), w)) for k, w in sorted(proven.items())))
    reports = []
    combined = set(proven)
    for directory in a.joins:
        raw = unpack(directory / "witnesses.tsv.gz")
        meta = json.loads((directory / "report.json").read_text())
        require(sha(raw) == meta["witness_sha256"], "join digest")
        keys = set()
        for l in raw.decode().splitlines():
            key, x, w = l.split()
            state = bytes.fromhex(x)
            require(sha(state) == key and key in targets and targets[key] == state and key not in keys,
                    "join key")
            check(state, decode(w))
            keys.add(key)
        reports.append(dict(directory=str(directory), sha256=sha(raw), rows=len(keys),
                            overlap_direct=len(keys & proven.keys()),
                            fresh_after_prior=len(keys - combined)))
        combined.update(keys)
    result = dict(captured_utc=captured, source_sha256={k: sha(v) for k,v in files.items()},
        direct_verified=len(proven), targets=len(targets), joins=reports,
        union=len(combined), unknown=len(targets)-len(combined),
        snapshot_sha256=sha(unpack(a.output / "snapshot.tsv.gz")),
        seconds=perf_counter()-t,
        scope="Complete lines read from live files independently; not an atomic snapshot. "
              "All captured positive witnesses replayed in both models.")
    (a.output / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
