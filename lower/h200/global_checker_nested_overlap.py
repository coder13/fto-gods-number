"""Fixed-frame intersection with a frozen symbolic product, with native codecs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile
import gzip
import struct
import time

from family_wave_mixed_incidence_verify import AS, BS
from model import identity, moves, play, require, solved

HERE = Path(__file__).resolve().parent
BANK = HERE / "results/nested-factors-v1/banks-ab.json.gz"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--symbolic", type=Path, required=True, help="frozen factors.bin")
    ap.add_argument("--centers", type=Path, required=True, help="native conjugate table")
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--hits", type=Path, required=True)
    ap.add_argument("--edge-cache", type=Path, required=True,
                    help="fresh output for fixed-frame inverse edge distance codec")
    a = ap.parse_args()
    require(not any(p.exists() for p in (a.output, a.hits, a.edge_cache)), "fresh outputs")
    start = time.perf_counter()
    bank = json.loads(gzip.decompress(BANK.read_bytes()))
    with tempfile.TemporaryDirectory(prefix="fto-nested-overlap-") as tmp:
        d = Path(tmp)
        edge, join = d / "edge", d / "join"
        for src, exe in (("global_checker_nested_overlap_edge.cpp", edge),
                         ("global_checker_nested_overlap.cpp", join)):
            subprocess.run(["c++", "-O3", "-std=c++17", str(HERE / src), "-o", str(exe)],
                           check=True)
        tr = []
        for m in moves:
            p = [x - 24 for x in m[24:36]]
            tr.append([p.index(i) for i in range(12)])
        # Extract physical edge arrangements without loading the product.
        with a.symbolic.open("rb") as f, (d / "edge-input").open("wb") as out:
            f.seek(576 * 120)
            nc = struct.unpack("<I", f.read(4))[0]
            f.read(24 * nc)
            nb = struct.unpack("<I", f.read(4))[0]
            for _ in range(nb):
                row = f.read(60)
                require(len(row) == 60, "body row")
                out.write(bytes(x - 24 for x in row[:12]))
            require(not f.read(1), "trailing source")
        proc = subprocess.run([edge, d / "edge-input", d / "paths", a.edge_cache],
                              input="\n".join(" ".join(map(str, r)) for r in tr),
                              text=True, capture_output=True, check=True)
        require(int(proc.stdout) == nb, "edge paths")
        # The lowest-index descending move defines one deterministic path per edge.
        with (d / "paths").open("rb") as f:
            for j in range(nb):
                w, length = struct.unpack("<QB", f.read(9))
                if j % 1000 == 0:
                    word = [(w >> (4 * k)) & 15 for k in range(length)]
                    s = play(solved, word)
                    with a.symbolic.open("rb") as source:
                        source.seek(576 * 120 + 4 + 24 * nc + 4 + 60 * j)
                        body = source.read(36)
                    require(s[24:36] == body[:12], "sample physical edge")
        with (d / "meta").open("wb") as f:
            f.write(solved)
            for m in moves:
                f.write(m)
            f.write(bytes(AS + BS))
            f.write(struct.pack("<I", len(bank["corner"])))
            for row in bank["corner"]:
                f.write(bytes.fromhex(row["state"])[:24])
                f.write(bytes([len(row["scramble"])]))
        result = json.loads(subprocess.check_output(
            [join, d / "meta", a.symbolic, d / "paths", a.centers, a.hits], text=True))
    result.update(seconds=round(time.perf_counter() - start, 3),
                  symbolic_sha256=sha256(a.symbolic.read_bytes()).hexdigest(),
                  scope="Exact fixed-frame intersection with the selected symbolic representatives "
                        "and a deterministic shortest-edge-path instantiation of the nested product. "
                        "Symmetry-closure intersection and other historical inventories are not counted.",
                  hit_format="little-endian uint32 body index, uint32 corner index, uint8 u/v/k costs")
    a.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
