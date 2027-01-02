"""Bounded raw-body coverage census for extensions up to five turns."""
import argparse
import csv
import json
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

from extend23 import check
from family_wave_body_multipath import decode, write_rows
from family_wave_body_pilot_audit import sha, unpack
from global_checker_target_ownership import Canonical
from model import corner_tree, group_actions, moves, play, require, undo


def main():
    p = argparse.ArgumentParser()
    p.add_argument("snapshot", type=Path)
    p.add_argument("closure", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--symmetry", action="store_true")
    p.add_argument("--region", type=Path)
    a = p.parse_args()
    require(not a.region or a.symmetry, "region requires symmetry")
    a.output.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    rows = {}
    for directory, filename, field in ((a.snapshot, "verified.tsv.gz", "verified_sha256"),
                                       (a.closure, "added.tsv.gz", "added_sha256")):
        raw = unpack(directory / filename)
        require(sha(raw) == json.loads((directory / "report.json").read_text())[field], "digest")
        for line in raw.decode().splitlines():
            parts = line.split()
            x, w = parts[1:3] if field == "verified_sha256" else parts[:2]
            require(x not in rows, "duplicate")
            check(bytes.fromhex(x), decode(w))
            rows[x] = w
    sources = sorted(rows.items())
    with tempfile.TemporaryDirectory(prefix="fto-slack-") as tmp:
        tmp = Path(tmp)
        engine, inp, sample, table = (tmp / n for n in ("engine", "input", "sample", "table"))
        flags = ["-DSLACK_CANONICAL"] if a.symmetry else []
        subprocess.run(["c++", "-O3", "-std=c++17", *flags, str(Path(__file__).with_suffix(".cpp")),
                        "-o", str(engine)], check=True)
        region = set()
        if a.region:
            raw = (a.region / "bodies.tsv").read_bytes()
            require(sha(raw) == json.loads((a.region / "manifest.json").read_text())["sha256"]["bodies.tsv"],
                    "region digest")
            region = {bytes.fromhex(l.split()[1]) for l in raw.decode().splitlines()}
        symmetry = ([*(v.hex() for pair in group_actions() for v in pair),
                     str(len(corner_tree())), *(c.hex() for c in sorted(corner_tree())),
                     str(len(region)), *(b.hex() for b in sorted(region))]
                    if a.symmetry else [])
        inp.write_text("\n".join([*(m.hex() for m in moves), *symmetry, str(len(sources)),
                                   *(x + " " + w for x, w in sources)]) + "\n")
        t = perf_counter()
        subprocess.run([str(engine), str(inp), str(sample), str(table)], check=True)
        native = perf_counter() - t
        with table.open() as f:
            census = [{k: int(v) for k, v in r.items()} for r in csv.DictReader(f, delimiter="\t")]
        receipts = []
        can = Canonical() if a.symmetry else None
        for line in sample.read_text().splitlines():
            fields = line.split()
            x, index, ext = fields[:3]
            if can:
                require(len(fields) == 4 and can.key(bytes.fromhex(x))[0].hex() == fields[3],
                        "native canonical sample")
            sx, sw = sources[int(index)]
            extension = decode(ext)
            solution = tuple(undo(extension)) + decode(sw)
            require(play(bytes.fromhex(sx), extension).hex() == x and
                    check(bytes.fromhex(x), solution) == check(bytes.fromhex(sx), decode(sw)),
                    "sample replay")
            receipts.append("\t".join((x, "".join(format(m, "x") for m in solution), sx, sw, ext)))
    write_rows(a.output / "sample.tsv.gz", receipts)
    if a.symmetry:
        for row in census:
            row["new_canonical"] = row.pop("new_raw")
            row["total_canonical"] = row.pop("total_raw")
    result = dict(sources=len(sources), region_bodies=len(region),
        native_seconds=native, wall_seconds=perf_counter()-start,
        census=census, sampled_dual_replays=len(receipts),
        sample_sha256=sha(unpack(a.output / "sample.tsv.gz")),
        scope=("Exact symmetry-quotiented census of extensions up to five turns. "
               if a.symmetry else "Exact raw-state census of extensions up to five turns. ") +
              "No global overlap check. Only the exported sample is independently replayed.")
    (a.output / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
