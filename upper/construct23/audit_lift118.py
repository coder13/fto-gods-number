"""Replay the frozen lift78 candidates and reconcile named live inventories."""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).with_name("lift118-audit")
WORK = Path("data/experiments")
sys.path[:0] = [str(ROOT / "upper/construct23/residual23"), str(ROOT / "lower/h200")]
from model import corner_tree, frames, play, undo
from finalize import canonical
from extend23 import check

def digest(x):
    return hashlib.sha256(x).hexdigest()

def load(p):
    return json.loads(p.read_text())

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def main():
    source = {"lift78": load(HERE.parent / "lift78-audit/lift78.json"),
              "lift102": load(HERE.parent / "lift102-audit/join102.json"),
              "join118": load(HERE / "join118.json")}
    expected = "8a91578a43cd8622c1fc019e60339f2a17986cdd30bcaee4f15de7f6496de978"
    require(digest((HERE / "join118.json").read_bytes()) == expected, "join118 hash")
    bodies = [bytes.fromhex(l.split()[0]) for l in
              (ROOT / "lower/h200/results/global-return-gaps.tsv").read_text().splitlines()]
    corners = sorted(corner_tree())
    q = load(WORK / "month/live24.json")["eligible"]
    keys = {}
    for name, entries in source.items():
        ks = set()
        for e in entries:
            i = e["index"]
            x = bytes.fromhex(e["state"])
            require(x == corners[e["corner"]] + bodies[e["row"]], "state provenance")
            require((q[i]["row"], q[i]["corner"]) == (e["row"], e["corner"]), "index")
            k = digest(canonical(x))
            require(k == e["canonical_sha256"] == q[i]["canonical_sha256"], "canonical")
            require(k not in ks, "duplicate orbit")
            ks.add(k)
            w = [int(c, 16) for c in e["word"]]
            require(len(w) == e["length"] <= 23, "length")
            g = check(x, w)
            require(g == frames[e["goal"]] == play(x, w), "dual replay")
            require(play(g, undo(w)) == x, "inverse replay")
        keys[name] = ks
    require(keys["lift78"] <= keys["lift102"] <= keys["join118"], "snapshot nesting")

    pre = WORK / "gpu-preflight"
    files = [pre / "bodycanon.bin", pre / "known-canon.bin",
             ROOT / "upper/construct23/residual23/final.tsv"]
    raw_b = files[0].read_bytes()
    raw_k = files[1].read_bytes()
    require(len(raw_b) % 36 == 0 and len(raw_k) % 60 == 0, "binary layout")
    body_set = {raw_b[i+24:i+60] for i in range(0, len(raw_b), 60)}
    known = {raw_k[i:i+60] for i in range(0, len(raw_k), 60)}
    final = {l.split()[0] for l in files[2].read_text().splitlines()[1:]
             if int(l.split()[1]) <= 23}
    files += [WORK / "month/live24.json",
              ROOT / "lower/h200/results/global-return-gaps.tsv"]
    # Compare complete labelled states under all symmetry actions against
    # current explicit row/corner inventories. No edge-only credit.
    explicit = defaultdict(list)
    tdir = ROOT / "upper/construct23"
    hitfiles = sorted(tdir.glob("round*_hits.tsv")) + sorted(
        f for f in tdir.glob("*_hits.tsv") if not f.name.startswith("round"))
    for f in hitfiles:
        for line in f.read_text().splitlines():
            if not line.strip():
                continue
            r, c, w = line.split()[:3]
            explicit[corners[int(c)] + bodies[int(r)]].append((f.name, int(r), int(c), w))
    from neighbor_seeds import ACTIONS
    from extend_gaps import transform
    matches = []
    for e in source["join118"]:
        x = bytes.fromhex(e["state"])
        cx = canonical(x)
        k = digest(cx)
        hit = set()
        for p, c in ACTIONS:
            y = transform(x, p, c)
            for rec in explicit.get(y, ()):
                name, r, corner, word = rec
                target = corners[corner] + bodies[r]
                require(check(target, [int(c, 16) for c in word]) in frames,
                        "explicit inventory replay")
                hit.add(rec)
        matches.append(dict(index=e["index"], sha256=k,
            prior78=k in keys["lift78"], prior102=k in keys["lift102"],
            complete_body=cx[24:] in body_set, known=cx in known,
            residual_final=k in final, explicit=sorted(hit)))
    summary = {
        "source_hashes": {
            "lift78": digest((HERE.parent / "lift78-audit/lift78.json").read_bytes()),
            "lift102": digest((HERE.parent / "lift102-audit/join102.json").read_bytes()),
            "join118": digest((HERE / "join118.json").read_bytes())},
        "inventory_hashes": {str(p): digest(p.read_bytes()) for p in files + hitfiles},
        "replayed": {n: len(ks) for n, ks in keys.items()},
        "lengths": dict(sorted(Counter(e["length"] for e in source["join118"]).items())),
        "new_vs_prior78": len(keys["join118"] - keys["lift78"]),
        "new_vs_prior102": len(keys["join118"] - keys["lift102"]),
        "new_vs_prior102_and_named": sum(
            not any(r[f] for f in ("prior102", "complete_body", "known", "residual_final", "explicit"))
            for r in matches),
        "named_inventory_matches": {
            field: sum(bool(r[field]) for r in matches)
            for field in ("complete_body", "known", "residual_final", "explicit")},
        "matches": matches,
        "scope": "Full-state symmetry reconciliation against the named inventories only. "
                 "Historical partial inventories outside these files are not excluded."
    }
    (HERE / "audit.json").write_text(json.dumps(summary, indent=2) + "\n")
    print({k:v for k,v in summary.items() if k not in ("inventory_hashes","matches","source_hashes")})

if __name__ == "__main__":
    main()
