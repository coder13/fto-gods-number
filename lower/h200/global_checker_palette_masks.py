"""Produce exact necessary corner masks for a frozen target-owned body region."""
import argparse
from array import array
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from global_checker_free_index import colour_rank
from model import require

HERE = Path(__file__).resolve().parent
REGION = HERE / "results/global-checker-target-ownership-v1/independent-region"


def digest(data):
    return sha256(data).hexdigest()


def run(bundle, region, limit, budget, masks):
    require(sys.byteorder == "little", "native tables require a little-endian host")
    manifest = json.loads((bundle/"manifest.json").read_text())
    require(manifest["format"] == "corner-palette-v1", "bundle format")
    files = {}
    for name, expected in manifest["sha256"].items():
        files[name] = (bundle/name).read_bytes()
        require(digest(files[name]) == expected, "bundle digest " + name)
    rm = json.loads((region/"manifest.json").read_text())
    bodies_raw = (region/"bodies.tsv").read_bytes()
    require(digest(bodies_raw) == rm["sha256"]["bodies.tsv"], "region digest")
    bodies = []
    for line in bodies_raw.decode().splitlines():
        i, b = line.split()
        require(int(i) == len(bodies) and len(bytes.fromhex(b)) == 36, "body order")
        bodies.append(bytes.fromhex(b))
    require(len(bodies) == rm["edges"] * rm["centres_per_edge"] == 8192, "region size")
    if limit:
        require(0 < limit <= len(bodies), "limit")
        bodies = bodies[:limit]
    require((masks is None) == (budget is None), "mask arguments")
    if masks: require(not masks.exists() and 0 <= budget <= 11, "mask destination")
    sites = manifest["sites"]
    colours = manifest["colours"]
    colour_map = bytes(colours.index(i) if i in colours else 255 for i in range(60))
    meta = bytes(sites) + colour_map + files["side-action-u8.bin"]
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d/"meta").write_bytes(meta)
        (d/"bodies").write_bytes(b"".join(bodies))
        exe = d/"masks"
        subprocess.run(["c++", "-O3", "-std=c++17", str(HERE/"global_checker_palette_masks.cpp"),
                        "-o", str(exe)], check=True)
        args = [str(exe), str(bundle), str(d/"meta"), str(d/"bodies")]
        if masks: args += [str(budget), str(masks)]
        hist = json.loads(subprocess.check_output(args, text=True))
    require(len(hist) == len(bodies) and all(sum(h) == 11520 for h in hist), "histogram mass")

    # Independent Python reconstruction on the first two complete corner rows.
    cs = array("H")
    cs.frombytes(files["corner-sym-u16le.bin"])
    side = array("H")
    side.frombytes(files["side-corner-u16le.bin"])
    if sys.byteorder != "little": cs.byteswap(); side.byteswap()
    sp, sc = files["palette-site-u8.bin"], files["palette-colour-u8.bin"]
    dist, action = files["distance-u8.bin"], files["side-action-u8.bin"]
    mins = [min(cs[c*288:(c+1)*288]) for c in range(11520)]
    reps = {c: i for i, c in enumerate(c for c in range(11520) if mins[c] == c)}
    ties = [[g for g in range(288) if cs[c*288+g] == mins[c]] for c in range(11520)]

    def images(p):
        return [colour_rank(tuple(sc[g*4+p[sp[g*12+j]]] for j in range(12)))
                for g in range(288)]

    def h(c, ranks):
        return dist[reps[mins[c]]*369600 + min(ranks[g] for g in ties[c])]

    for i, body in enumerate(bodies[:2]):
        a = tuple(colours.index(body[j-24]) for j in sites)
        z = tuple(colours.index(action[60+body[action[j]-24]]) for j in sites)
        ai, zi = images(a), images(z)
        counts = Counter(max(h(c, ai), h(side[c], zi)) for c in range(11520))
        require([counts[k] for k in range(12)] == hist[i], "Python control histogram")
    totals = [sum(h[d] for h in hist) for d in range(12)]
    mask_stats = {}
    for k in (7, 8, 9, 10, 11):
        sizes = [sum(h[:k+1]) for h in hist]
        mask_stats[k] = dict(surviving=sum(sizes), min_per_body=min(sizes),
                             max_per_body=max(sizes), empty_bodies=sizes.count(0))
    mask_hash = None
    if masks:
        data = masks.read_bytes()
        require(len(data) == len(bodies)*1440, "mask bytes")
        require(sum(x.bit_count() for x in data) == sum(totals[:budget+1]), "mask mass")
        mask_hash = digest(data)
    return dict(bodies=len(bodies), region_sha256=digest(bodies_raw),
                distance_sha256=digest(dist), histogram=totals, thresholds=mask_stats,
                per_body_histogram_sha256=digest(json.dumps(hist, separators=(",",":")).encode()),
                python_full_body_controls=min(2,len(bodies)), mask_budget=budget,
                mask_sha256=mask_hash,
                scope="Necessary joint corner/palette lower bounds for the frozen region. "
                      "Edges and the other palette coupling are ignored. Survivors are not solved. "
                      "No new global coverage or distance-24 certificate.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle", type=Path)
    p.add_argument("--region", type=Path, default=REGION)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--budget", type=int)
    p.add_argument("--masks", type=Path)
    a = p.parse_args()
    print(json.dumps(run(a.bundle, a.region, a.limit, a.budget, a.masks), indent=2))
