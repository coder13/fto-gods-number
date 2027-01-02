"""Check that the depth-10 MITM projection agrees with all depth-7 heads."""
from pathlib import Path
import hashlib, json, struct, time
root = Path(__file__).resolve().parent
start = time.monotonic()

def read_exact(f, n):
    b = f.read(n)
    if len(b) != n:
        raise ValueError("truncated head file")
    return b

def count(f):
    return struct.unpack("<I", read_exact(f, 4))[0]

def entries(f, n):
    while n:
        k = min(n, 100000)
        yield from struct.iter_unpack("<IB", read_exact(f, 5*k))
        n -= k

rows = []
with (root / "body-heads7.bin").open("rb") as a, (root / "body-mitm10.bin").open("rb") as b:
    for s in range(24):
        n = count(a)
        old = dict(entries(a, n))
        assert len(old) == n
        n10 = count(b)
        checked = 0
        for rank, cost in entries(b, n10):
            if cost <= 7:
                assert old.pop(rank) == cost, (s, rank, cost)
                checked += 1
        assert not old and checked == n
        rows.append(dict(slice=s, depth7=n, depth10=n10, matched=checked))
    assert not a.read(1) and not b.read(1)

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

out = dict(scope="Exact edge and one-center-palette projection; no corners or opposite centers.",
           rows=rows, depth7_sha256=sha(root / "body-heads7.bin"),
           depth10_sha256=sha(root / "body-mitm10.bin"), seconds=time.monotonic()-start)
(root / "body-mitm10-crosscheck.json").write_text(json.dumps(out, indent=2)+"\n")
print("matched", sum(r["matched"] for r in rows), "in", out["seconds"])
