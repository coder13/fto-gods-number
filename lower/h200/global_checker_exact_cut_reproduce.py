"""Rebuild the packed-slice input and rerun the exact-cut pilot locally."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile

from global_checker_exact_cut_pilot import run, self_test
from model import solved

HERE = Path(__file__).resolve().parent
DATA = HERE / "results/global-checker-stripe-audit-v1"
PAIRS = HERE / "results/family-wave/repeated-edge-v1"


def reproduce():
    manifest = json.loads((DATA / "manifest.json").read_text())["packed_members"]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        with tarfile.open(DATA / "packed-input.tar.gz", "r:gz") as archive:
            for name, digest in manifest.items():
                data = archive.extractfile(name).read()
                if hashlib.sha256(data).hexdigest() != digest:
                    raise ValueError("archive member hash: "+name)
                (tmp/name).write_bytes(data)
        edges = []
        for folder in sorted(PAIRS.glob("pair-*")):
            bodies = gzip.decompress((folder/"bodies.bin.gz").read_bytes())
            edges.append(bodies[:12])
        if len(edges) != 48 or len(set(edges)) != 48:
            raise ValueError("edge inventory")
        (tmp/"query").write_bytes(b"".join(solved[:24]+e+solved[36:] for e in edges))
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_stripe_baseline.cpp"),
                        "-o",str(tmp/"baseline")],check=True)
        subprocess.run([str(tmp/"baseline"),str(tmp),str(tmp/"query"),str(tmp/"flags")],check=True)
        result = run(DATA/"packed-input.tar.gz",tmp/"flags.packed")
        result["exhaustive_toy_controls"] = self_test()
        return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args = p.parse_args()
    text = json.dumps(reproduce(),indent=2)+"\n"
    if args.output:
        args.output.write_text(text)
    print(text,end="")
