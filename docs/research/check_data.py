"""Check local experiment inputs against the frozen SHA-256 manifest."""
import argparse
import csv
import hashlib
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Root of the local dataset or checkout")
    parser.add_argument("paths", nargs="*", help="Repository-relative files, default all")
    args = parser.parse_args()
    base = args.root.resolve(strict=True)
    with Path(__file__).with_name("local-data.tsv").open(newline="") as stream:
        entries = {r["path"]: r for r in csv.DictReader(stream, delimiter="\t")}
    paths = args.paths or list(entries)
    total = 0
    for name in paths:
        if name not in entries:
            parser.error(f"Not in the manifest: {name}")
        entry = entries[name]
        path = (base / name).resolve()
        if not path.is_relative_to(base) or not path.is_file():
            parser.error(f"Missing local file or path outside root: {name}")
        size = path.stat().st_size
        if size != int(entry["bytes"]):
            parser.error(f"Unexpected byte count: {name}")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        if digest.hexdigest() != entry["sha256"]:
            parser.error(f"SHA-256 mismatch: {name}")
        total += size
    print(f"Verified {len(paths):,} files, {total:,} bytes.")


if __name__ == "__main__":
    main()
