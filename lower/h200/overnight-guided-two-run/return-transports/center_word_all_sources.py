"""Collect every source key in the bounded three-move projection."""
from pathlib import Path
import struct

root = Path(__file__).resolve().parent
raw = (root/"fiber-neighbors-three.bin").read_bytes()
keys = sorted({k for k, _ in struct.iter_unpack("<QH", raw)})
assert len(keys) == 2456342
with (root/"center-word-all-source-keys.bin").open("wb") as f:
    for k in keys:
        f.write(struct.pack("<Q", k))
print("Exported", len(keys), "source keys")
