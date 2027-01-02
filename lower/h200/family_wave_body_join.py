"""Batch four- or five-turn body joins between frozen verified scrambles."""
import argparse
import gzip
import json
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

from extend23 import check
from family_wave_body_multipath import decode, write_rows
from family_wave_body_pilot_audit import sha, unpack
from model import moves, play, require, undo


def main():
    p = argparse.ArgumentParser()
    p.add_argument("snapshot", type=Path)
    p.add_argument("closure", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--exclude", action="append", type=Path, default=[])
    p.add_argument("--limit", type=int, default=2261)
    p.add_argument("--bridge", type=int, choices=(4, 5), default=4)
    p.add_argument("--pair-cap", type=int, default=100_000_000)
    a = p.parse_args()
    require(1 <= a.limit <= 2261 and 1 <= a.pair_cap <= 1_000_000_000, "work limit")
    a.output.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    bank = {}
    for directory, file, field in ((a.snapshot, "verified.tsv.gz", "verified_sha256"),
                                  (a.closure, "added.tsv.gz", "added_sha256")):
        raw = unpack(directory / file)
        require(sha(raw) == json.loads((directory / "report.json").read_text())[field], "digest")
        for line in raw.decode().splitlines():
            parts = line.split()
            x, w = parts[1:3] if field == "verified_sha256" else parts[:2]
            require(x not in bank, "duplicate source")
            bank[x] = w
    sources = []
    for x, w in sorted(bank.items())[:a.limit]:
        x = bytes.fromhex(x)
        goal = check(x, decode(w))
        sources.append((x, goal, tuple(undo(decode(w)))))
    body = sources[0][0][24:]
    require(all(x[24:] == body for x, _, _ in sources), "single body")
    excluded = {x for x, _, _ in sources}
    hashes = []
    for path in a.exclude:
        raw = unpack(path)
        hashes.append(sha(raw))
        for line in raw.decode().splitlines():
            _, x, w = line.split()
            x = bytes.fromhex(x)
            if x[24:] == body:
                check(x, decode(w))
                excluded.add(x)
    with tempfile.TemporaryDirectory(prefix="fto-join4-") as tmp:
        tmp = Path(tmp)
        engine, inp, out, stats = (tmp / n for n in ("engine", "input", "out", "stats"))
        subprocess.run(["c++", "-O3", "-std=c++17", str(Path(__file__).with_suffix(".cpp")),
                        "-o", str(engine)], check=True)
        inp.write_text("\n".join([*(m.hex() for m in moves), str(len(sources)),
            *(f"{x.hex()} {g.hex()} {''.join(format(m,'x') for m in f) or '-'}"
              for x, g, f in sources)]) + "\n")
        t = perf_counter()
        subprocess.run([str(engine), str(inp), str(out), str(stats), str(a.bridge - 2),
                        str(a.pair_cap)], check=True)
        native = perf_counter() - t
        prefix_count, entries, probes, pairs, found, truncated = map(int, stats.read_text().split())
        rows, provenance = [], []
        for line in out.read_text().splitlines():
            c, pi, cut, left, right, si, split = line.split()
            pi, cut, left, right, si, split = map(int, (pi, cut, left, right, si, split))
            x = bytes.fromhex(c) + body
            _, goal, pf = sources[pi]
            _, sg, sf = sources[si]
            l = divmod(left, 16)
            r = tuple((right >> (4 * j)) & 15 for j in reversed(range(a.bridge - 2)))
            require(0 <= cut <= len(pf) and 0 <= split <= len(sf), "cut")
            mid = play(goal, pf[:cut] + l)
            suffix_start = play(sg, sf[:split])
            require(play(mid, r)[24:] == suffix_start[24:], "body alignment")
            forward = pf[:cut] + l + r + sf[split:]
            sol = tuple(undo(forward))
            require(len(sol) <= 23 and play(goal, forward) == x and check(x, sol) == goal,
                    "dual replay")
            if x in excluded:
                continue
            excluded.add(x)
            key = sha(x)
            rows.append("\t".join((key, x.hex(), "".join(format(m, "x") for m in sol))))
            provenance.append("\t".join(map(str, (key, pi, cut, left, right, si, split))))
        require(len(out.read_text().splitlines()) == found, "native count")
    write_rows(a.output / "witnesses.tsv.gz", sorted(rows))
    write_rows(a.output / "provenance.tsv.gz", sorted(provenance))
    result = dict(sources=len(sources), bridge=a.bridge, excluded_sha256=hashes, prefix_states=prefix_count,
        index_entries=entries, probes=probes, affordable_pairs=pairs, native_targets=found,
        pair_cap=a.pair_cap, truncated=bool(truncated),
        new=len(rows), native_seconds=native, wall_seconds=perf_counter()-start,
        witness_sha256=sha(unpack(a.output / "witnesses.tsv.gz")),
        provenance_sha256=sha(unpack(a.output / "provenance.tsv.gz")),
        scope="Raw aligned bridges between frozen cuts. Positive-only, "
              "no global coverage claim; excludes only supplied inventories.")
    (a.output / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
