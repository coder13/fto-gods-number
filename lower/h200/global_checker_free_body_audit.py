"""Replay the frozen free-body certificate and intersect named body inventories."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path

from extend23 import check
from global_checker_body_union import body_keys
from model import corner_tree, frames, group_actions, play, require

HERE = Path(__file__).resolve().parent
DATA = HERE / "results/free-body-0198465b32a7/ledger.txt.gz"
PROOF = HERE.parents[1] / "lean/Fto/Lower/FreeBody0198465b32a7.lean"
NAMES = ("gaps", "inverse", "refresh", "return", "ring")


def digest(data):
    return sha256(data).hexdigest()


def audit():
    raw = gzip.decompress(DATA.read_bytes())
    lines = raw.decode().splitlines()
    tag, body_hex = lines[0].split()
    body = bytes.fromhex(body_hex)
    require(tag == "FTO1" and len(body) == 36, "ledger header")
    corners = sorted(corner_tree())
    require(len(corners) == 11520 and len(lines) == 11521, "ledger length")
    for corner, word in zip(corners, lines[1:], strict=True):
        moves = tuple(int(c, 16) for c in word) if word != "-" else ()
        state = corner + body
        require(len(moves) <= 23 and play(state, moves) in frames, "native replay")
        check(state, moves)
    acts = [(p, c + bytes(196)) for p, c in group_actions()]
    low, stabilizer = body_keys(body, acts)
    images = {bytes(body[j-24] for j in p[24:]).translate(c) for p, c in acts}
    require(len(acts) == 576 and len(images) * len(stabilizer) == 576, "orbit")
    intersections = {}
    for name in NAMES:
        path = HERE / f"results/global-{name}-completed.tsv"
        rows = [line.split()[0] for line in path.read_text().splitlines() if line.split()]
        intersections[name] = sum(bytes.fromhex(row) in images for row in rows)
    return {
        "body": body.hex(), "canonical_body": low.hex(),
        "ledger_uncompressed_sha256": digest(raw),
        "proof_sha256": digest(PROOF.read_bytes()),
        "dual_replayed_corners": len(corners),
        "body_images": len(images), "body_stabilizer": len(stabilizer),
        "named_inventory_matching_rows": intersections,
        "raw_framed_states": len(images) * len(corners),
        "rotation_classes_if_free": len(images) * len(corners) // 12,
        "scope": "One body orbit. Named completed inventories only; historical partial "
                 "coverage and other inventories are not reconciled. Rotation mass "
                 "assumes the free rotation action of the census.",
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
