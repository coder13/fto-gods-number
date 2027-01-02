"""Exact batched masks for the archived two-turn prefix-rewrite screen.

A bit is a source corner index, not a global puzzle-state identifier.
The result is positive-only. Materialize and replay before crediting a target.
"""
import argparse
import gzip
import hashlib
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PILOT = ROOT / "upper/construct23/body_pilot"
sys.path[:0] = [str(PILOT), str(ROOT / "lower/h200")]
from model import identity, moves, play, frames
from neighbor_transfer import ball
from two_entry_screen import replacement
from wave_neighbor_cover import bundles


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inverse(p):
    out = bytearray(len(p))
    for i, x in enumerate(p):
        out[x] = i
    return bytes(out)


class PrefixMasks:
    """Cache exact short actions, sharing prefix work across source families."""
    def __init__(self):
        self.paths = ball(4)
        self.inverse_paths = {inverse(p): w for p, w in self.paths.items()}
        self.imoves = [inverse(m) + bytes(range(60, 256)) for m in moves]
        self.cache = {}

    def rewrite(self, pair, prefix, length):
        key = (pair, prefix, length)
        if key in self.cache:
            return self.cache[key]
        back = tuple(m ^ 8 for m in reversed(pair))
        # Inverse permutations turn right composition into byte translation.
        state = inverse(play(identity, back))
        answer = None
        for k in range(len(prefix) + 1):
            v = self.inverse_paths.get(state)
            if v is not None and len(v) + length - k <= 23:
                answer = (v, k)
                break
            if k < len(prefix):
                state = state.translate(self.imoves[prefix[k]])
        self.cache[key] = answer
        return answer

    def groups(self, words):
        groups = defaultdict(int)
        for i, w in enumerate(words):
            if len(w) >= 22:
                groups[(len(w), w[:3])] |= 1 << i
        return groups

    def missing(self, pair, groups):
        bad = 0
        for (length, prefix), mask in groups.items():
            if self.rewrite(pair, prefix, length) is None:
                bad |= mask
        return bad


def sources(stage, count):
    rows = []
    for folder in bundles(stage):
        manifest = json.loads((folder / "manifest.json").read_text())
        for row, record in manifest.items():
            rows.append((int(row), folder, record))
    rows.sort()
    # Deterministic spread across the frozen inventory, without inspecting words.
    picks = [rows[i * (len(rows) - 1) // max(1, count - 1)] for i in range(count)]
    result = []
    for row, folder, rec in picks:
        raw = gzip.decompress((folder / f"{row}.txt.gz").read_bytes())
        if sha(raw) != rec["ledger_sha256"]:
            raise ValueError(f"bad ledger hash {row}")
        lines = raw.decode().splitlines()
        if lines[0] != "FTO1 " + rec["body"] or len(lines) != 11521:
            raise ValueError(f"bad ledger format {row}")
        words = [tuple(int(c, 16) for c in w) if w != "-" else () for w in lines[1:]]
        if any(len(w) > 23 for w in words):
            raise ValueError(f"overlong witness {row}")
        result.append((row, bytes.fromhex(rec["body"]), words, rec["ledger_sha256"]))
    return result


def run(count, controls):
    t = time.perf_counter()
    src = sources(114, count)
    engine = PrefixMasks()
    groups = [engine.groups(w) for _, _, w, _ in src]
    prep = time.perf_counter() - t
    pairs = [(a, b) for a in range(16) for b in range(16) if a % 8 != b % 8]
    t = time.perf_counter()
    masks = [[engine.missing(pair, g) for pair in pairs] for g in groups]
    elapsed = time.perf_counter() - t
    t = time.perf_counter()
    checks = 0
    for si, (_, body, words, _) in enumerate(src):
        # All corners for a fixed spread of pair IDs, including both directions.
        for pi in sorted(set(i * (len(pairs) - 1) // max(1, controls - 1)
                             for i in range(controls))):
            pair = pairs[pi]
            expected = 0
            for j, w in enumerate(words):
                if len(w) >= 22 and replacement(engine.paths, pair, w) is None:
                    expected |= 1 << j
            if expected != masks[si][pi]:
                raise AssertionError(f"mask mismatch {si} {pair}")
            # Independent native action check for a deterministic spread of hits.
            hit_count = 0
            for j, w in enumerate(words):
                if len(w) < 22 or (expected >> j) & 1:
                    continue
                answer = engine.rewrite(pair, w[:3], len(w))
                v, k = answer
                sol = v + w[k:]
                back = tuple(m ^ 8 for m in reversed(pair))
                if play(identity, back + w) != play(identity, sol) or len(sol) > 23:
                    raise AssertionError("bad rewrite")
                hit_count += 1
                if hit_count == 8:
                    break
            checks += 1
    audit = time.perf_counter() - t
    digest = sha(b"".join(m.to_bytes(1440, "little") for row in masks for m in row))
    return dict(source_rows=[r for r, _, _, _ in src],
                source_hashes=[h for _, _, _, h in src],
                entrances=len(pairs), mask_sha256=digest,
                prefix_cache_entries=len(engine.cache),
                source_prefix_groups=[len(g) for g in groups],
                passing_pairs=sum(m == 0 for row in masks for m in row),
                missing_total=sum(m.bit_count() for row in masks for m in row),
                reference_pair_checks=checks, setup_seconds=round(prep, 3),
                mask_seconds=round(elapsed, 3), reference_audit_seconds=round(audit, 3),
                scope="Exact source-index masks for the existing k<=3, ball<=4 rewrite. No target or global credit.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--sources", type=int, default=4)
    p.add_argument("--controls", type=int, default=4)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    if not (2 <= a.sources <= 114 and 1 <= a.controls <= 224):
        p.error("sources must be 2..114 and controls 1..224")
    result = json.dumps(run(a.sources, a.controls), indent=2) + "\n"
    if a.output:
        a.output.write_text(result)
    print(result)
