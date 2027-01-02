"""Count an exact union of two selected middle/inner product banks."""
import argparse
from hashlib import sha256
import gzip
import json
from pathlib import Path
import struct
import subprocess
import tempfile

from global_checker_center_kernel import word
from model import moves, play, require, solved, undo

HERE = Path(__file__).resolve().parent
BANK = HERE / "results/nested-factors-v1/banks-ab.json.gz"


def read_records(path, width):
    with path.open("rb") as f:
        while row := f.read(width):
            require(len(row) == width, "record")
            yield row


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--centers", type=Path, required=True, help="9-byte center/cost table")
    ap.add_argument("--fibre", type=Path, required=True, help="18-byte fibre witness table")
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    require(not a.output.exists(), "fresh output")
    bank = json.loads(gzip.decompress(BANK.read_bytes()))
    corners = [(bytes.fromhex(r["state"])[:24], len(r["scramble"])) for r in bank["corner"]]
    with tempfile.TemporaryDirectory(prefix="fto-joint-count-") as tmp:
        d = Path(tmp)
        meta, exe = d/"meta", d/"count"
        with meta.open("wb") as f:
            for m in moves:
                f.write(m[:24])
            f.write(struct.pack("<I", len(corners)))
            for c, k in corners:
                f.write(c + bytes([k]))
        subprocess.run(["c++", "-O3", "-std=c++17",
                        str(HERE/"global_checker_joint_fibre_union.cpp"), "-o", str(exe)],
                       check=True)

        # Independent physical-model controls, including actual shared centers.
        sample_b = {}
        with a.fibre.open("rb") as f:
            while row := f.read(18):
                sample_b.setdefault(struct.unpack_from("<Q", row)[0], row)
                # Use a deterministic spread across the native hash-table output.
                f.seek(18*997, 1)
        sample_a = {}
        for row in read_records(a.centers, 9):
            key, cost = struct.unpack("<QB", row)
            if key in sample_b or len(sample_a) < 128:
                sample_a[key] = row
        shared = sorted(set(sample_a) & set(sample_b))[:128]
        only_b = sorted(set(sample_b) - set(sample_a))[:128]
        only_a = sorted(set(sample_a) - set(sample_b))[:128]
        require(len(shared) >= 32 and len(only_a) == len(only_b) == 128, "control mix")
        sa = {k: sample_a[k] for k in shared + only_a}
        sb = {k: sample_b[k] for k in shared + only_b}
        (d/"a").write_bytes(b"".join(sa.values()))
        (d/"b").write_bytes(b"".join(sb.values()))
        actual = json.loads(subprocess.check_output([exe, d/"a", d/"b", meta], text=True))
        states = {}
        def record(key, c, cost):
            if cost <= 23:
                states[key, c] = min(states.get((key, c), 99), cost)
        for key, row in sa.items():
            cost = row[8]
            for c, k in corners:
                record(key, c, cost+k)
        for key, row in sb.items():
            _, u, v, du, dv = struct.unpack("<QIIBB", row)
            w = word(u, du) + undo(word(v, dv))
            for c, k in corners:
                out = play(c + solved[24:], w)[:24]
                record(key, out, du+dv+k)
        hist = [0]*24
        for cost in states.values():
            hist[cost] += 1
        require(hist == actual["joint_cost_hist"], "independent joint controls")
        result = json.loads(subprocess.check_output([exe, a.centers, a.fibre, meta], text=True))
    edge = json.loads((HERE/"results/nested-factors-v1/edge-hist.json").read_text())["histogram"]
    joint = result["joint_cost_hist"]
    n = sum(x*y for i, x in enumerate(edge) for j, y in enumerate(joint) if i+j <= 23)
    result.update(fixed_frame_states=n, minimum_symmetry_classes=(n+575)//576,
                  control_shared_centers=len(shared), control_a_only=len(only_a),
                  control_b_only=len(only_b), control_histogram_match=True,
                  scope="Exact union of the selected A and B middle witnesses with the "
                        "225 corner witnesses, truncated at cost 23; then a deterministic "
                        "outer edge witness. No symmetry-closure or historical union count.",
                  input_sha256={str(p): sha256(p.read_bytes()).hexdigest()
                                for p in (a.centers, a.fibre)})
    a.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
