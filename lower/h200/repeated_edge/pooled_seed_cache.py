"""Checked local cache of the fully replayed pooled seed inventory.

The cache is intended for a trusted local directory. Its hashes detect stale
inputs and corruption; they do not authenticate data from an untrusted party.
"""
import hashlib
import json
import inspect
import struct
import zlib
from pathlib import Path
from wave_neighbor_cover import bundles

RECORD = struct.Struct("<HHB23s")
MAGIC = b"FTOPSEED1"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(schedule, seed, stage, builder):
    h = hashlib.sha256()
    h.update(inspect.getsource(builder).encode())
    files = [schedule, seed, Path(__file__), Path(inspect.getfile(builder)),
             Path(__file__).with_name("pooled_body_index.py")]
    root = Path(__file__).resolve().parents[3]
    files += [root / p for p in ("lower/h200/model.py", "lower/h200/global_checker_body_union.py",
               "lower/h200/extend23.py", "lower/h200/inverse_six_test.py",
               "lower/h200/global_checker_pooled_closure.py",
               "upper/construct23/extend_gaps.py", "upper/construct23/body_pilot/wave_neighbor_cover.py")]
    if builder.__name__ == "load_fast":
        files += [root / p for p in ("lower/h200/repeated_edge/pooled_two_turn_closure.py",
            "lower/h200/repeated_edge/dual_replay.py",
            "lower/h200/repeated_edge/dual_replay.cpp", "lower/h200/positive.py",
            "lower/h200/audit_rows.py", "upper/convert.py", "upper/stickers32.py",
            "lean/Fto/Data.lean")]
    for folder in bundles(stage):
        files.append(folder / "manifest.json")
        parent = folder.parent
        if (parent / "selection.json").exists() and (parent / "transferred.tsv").exists():
            files += [parent / "selection.json", parent / "transferred.tsv"]
            if (parent / "prefill.tsv").exists():
                files.append(parent / "prefill.tsv")
        else:
            files += sorted(folder.glob("*.txt.gz"))
    for path in files:
        h.update(path.name.encode() + b"\0" + bytes.fromhex(digest(path.read_bytes())))
    return h.hexdigest()


def save(path, binding, data):
    bodies, available, domains, initial = data
    raw = bytearray()
    for n in sorted(bodies):
        mask = sum(1 << i for i in domains[n])
        raw.extend(struct.pack("<H", n) + bodies[n] + mask.to_bytes(1440, "little"))
    raw.extend(struct.pack("<I", sum(len(v) for v in available.values())))
    for n in sorted(available):
        for i, word in sorted(available[n].items()):
            if len(word) > 23:
                raise ValueError("overlong seed")
            raw.extend(RECORD.pack(n, i, len(word), bytes(word)))
    header = json.dumps(dict(binding=binding, sha256=digest(raw), initial=initial,
                             bodies=len(bodies)), sort_keys=True).encode()
    payload = MAGIC + struct.pack("<I", len(header)) + header + zlib.compress(raw, 1)
    with path.open("xb") as f:
        f.write(payload)


def load(path, binding):
    data = path.read_bytes()
    if not data.startswith(MAGIC):
        raise ValueError("cache magic")
    pos = len(MAGIC)
    size, = struct.unpack_from("<I", data, pos)
    pos += 4
    header = json.loads(data[pos:pos + size])
    if header["binding"] != binding:
        raise ValueError("stale cache")
    raw = zlib.decompress(data[pos + size:])
    if digest(raw) != header["sha256"]:
        raise ValueError("cache digest")
    pos = 0
    bodies, domains, available = {}, {}, {}
    for _ in range(header["bodies"]):
        n, = struct.unpack_from("<H", raw, pos)
        pos += 2
        bodies[n] = raw[pos:pos + 36]
        pos += 36
        mask = int.from_bytes(raw[pos:pos + 1440], "little")
        pos += 1440
        domains[n] = {i for i in range(11520) if mask >> i & 1}
        available[n] = {}
    count, = struct.unpack_from("<I", raw, pos)
    pos += 4
    for _ in range(count):
        n, i, length, word = RECORD.unpack_from(raw, pos)
        pos += RECORD.size
        if length > 23 or i not in domains[n] or i in available[n]:
            raise ValueError("cache record")
        available[n][i] = tuple(word[:length])
    initial = sum(len(domains[n]) - len(available[n]) for n in bodies)
    if pos != len(raw) or initial != header["initial"]:
        raise ValueError("cache totals")
    return bodies, available, domains, initial


def load_or_build(path, schedule, seed, builder):
    if path is None:
        return builder(schedule, seed)
    stage = json.loads(schedule.read_text())["stage"]
    binding = fingerprint(schedule, seed, stage, builder)
    if path.exists():
        return load(path, binding)
    data = builder(schedule, seed)
    save(path, binding, data)
    return data
