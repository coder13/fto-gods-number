"""Check the frozen native sample and primitive serialization used in Lean."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "lower/h200"))
from model import solved, moves, rotations, frames, play

bridge = (Path(__file__).resolve().parent / "PiNativeBridge.lean").read_text()
link = (Path(__file__).resolve().parent / "NativeSliceLink.lean").read_text()

def table(name):
    section = re.search(r"def " + name + r" : Nat → Nat\n(.*?)(?=\ndef |\ntheorem )",
                        bridge, re.S).group(1)
    return {int(i): int(n, 16).to_bytes(60, "little")
            for i, n in re.findall(r"\| (\d+) => (0x[0-9a-f]+)", section)}

assert table("ns") == {0: solved}
assert table("nm") == dict(enumerate(moves))
assert table("nr") == dict(enumerate(rotations))
raw = gzip.decompress((root / "lower/h200/results/global-checker-unseamed-slice6.tsv.gz").read_bytes())
state_hex, word_hex = raw.splitlines()[0].decode().split()
sample = bytes.fromhex(state_hex)
packed = int(re.search(r"def sample : Nat :=\s*(0x[0-9a-f]+)", link).group(1), 16)
word = list(map(int, re.search(r"def sampleWord : List Move := \[([^]]+)\]", link)
                .group(1).split(",")))
assert packed.to_bytes(60, "little") == sample
assert word == [int(c, 16) for c in word_hex]
assert play(frames[1], [8,10,5,8,3,12,11,12,3,12,11,12,9]) == sample
assert play(sample, word) == frames[1]
print(json.dumps({
    "primitive_moves": len(moves), "primitive_frames": len(rotations),
    "sample_solution_length": len(word),
    "native_export_uncompressed_sha256": hashlib.sha256(raw).hexdigest(),
    "scope": "Primitive serialization and first export row. The Lean family uses "
             "its own indexed core words; the complete native export set comparison "
             "is a separate native audit."
}, indent=2))
