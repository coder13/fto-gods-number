"""Exact corner + one colour per checkerboard-side projected distances."""
import argparse
from array import array
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import time

from family_wave_mixed_incidence_verify import AS, BS
from global_checker_free_index import colour_rank
from model import corner_tree, frames, group_actions, moves, require, solved, step

HERE = Path(__file__).resolve().parent
MASKS = [m for m in range(4096) if m.bit_count() == 3]
MI = {m: i for i, m in enumerate(MASKS)}


def mask_image(mask, sites):
    return sum(((mask >> sites[i]) & 1) << i for i in range(12))


def write_u16(path, rows):
    with path.open("wb") as f:
        array("H", (n for row in rows for n in row)).tofile(f)


def build(pair, folder, export=None):
    corners = sorted(corner_tree())
    ci = {v: i for i, v in enumerate(corners)}
    x, y = pair
    syms = [(p, c) for p, c in group_actions()
            if {p[i] for i in AS} == set(AS) and c[x] == x and c[y] == y]
    require(len(syms) in (24, 72), "stabilizer size")
    for p, c in syms:
        ip = bytes(p.index(i) for i in range(60))
        require(all(step(ip, step(m, p)) in moves for m in moves), "move conjugation")
        require(all(bytes(c[f[p[i]]] for i in range(60)) in frames for f in frames),
                "goal preservation")
    cm = [[ci[bytes(v[m[i]] for i in range(24))] for m in moves] for v in corners]
    cs = [[ci[bytes(c[v[p[i]]] for i in range(24))] for p,c in syms] for v in corners]
    def site_action(sites, p):
        return [sites.index(p[i]) for i in sites]
    def table(sites, actions):
        return [[MI[mask_image(v, site_action(sites, p))] for v in MASKS] for p in actions]
    ma, mb = (table(sites, moves) for sites in (AS, BS))
    sa, sb = (table(sites, [p for p,c in syms]) for sites in (AS, BS))
    def mask(s, sites, color):
        return MI[sum((s[i] == color) << j for j,i in enumerate(sites))]
    goals = [(ci[f[:24]], mask(f, AS, x), mask(f, BS, y)) for f in frames]
    with (folder / "input").open("wb") as f:
        array("I", [len(syms)]).tofile(f)
        for t in (cm, cs):
            array("H", (n for row in t for n in row)).tofile(f)
        for t in (ma, mb, sa, sb):
            f.write(bytes(n for row in t for n in row))
        array("H", (n for row in goals for n in row)).tofile(f)
    exe = folder / "build"
    subprocess.run(["c++", "-O3", "-std=c++17", str(HERE / "global_checker_cross_palette.cpp"),
                    "-o", str(exe)], check=True)
    with (folder / "input").open("rb") as f:
        result = json.loads(subprocess.check_output([str(exe), str(folder / "distance")], stdin=f))
    dist = (folder / "distance").read_bytes()
    reps = [i for i, row in enumerate(cs) if min(row) == i]
    rid = {v:i for i,v in enumerate(reps)}
    ties = [[g for g,v in enumerate(row) if v == min(row)] for row in cs]
    def lookup(s):
        c, a, b = ci[s[:24]], mask(s, AS, x), mask(s, BS, y)
        low = min(sa[g][a]*220+sb[g][b] for g in ties[c])
        return dist[rid[min(cs[c])]*220**2+low]
    require(all(lookup(f) == 0 for f in frames), "goal lookup")
    if export:
        export.mkdir()
        write_u16(export / "corner-sym-u16le", cs)
        (export / "sym-a").write_bytes(bytes(n for row in sa for n in row))
        (export / "sym-b").write_bytes(bytes(n for row in sb for n in row))
        shutil.copyfile(folder / "distance", export / "distance")
    # Direct unquotiented BFS checks transitions and distances independently
    # through depth three. Also compare the projected action on physical walks.
    def projected(s):
        return (ci[s[:24]], mask(s, AS, x), mask(s, BS, y))
    def next_projected(z, m):
        c, a, b = z
        return cm[c][m], ma[m][a], mb[m][b]
    def projected_distance(z):
        c,a,b = z
        low = min(sa[g][a]*220+sb[g][b] for g in ties[c])
        return dist[rid[min(cs[c])]*220**2+low]
    frontier = set(goals)
    seen = set(frontier)
    for d in range(1, 4):
        frontier = {next_projected(z,m) for z in frontier for m in range(16)} - seen
        require(all(projected_distance(z) == d for z in frontier), "shallow distance")
        seen.update(frontier)
    rng = random.Random(2317)
    for _ in range(128):
        s = solved
        for _ in range(23):
            m = rng.randrange(16)
            t = step(s, moves[m])
            require(next_projected(projected(s), m) == projected(t), "physical projection")
            s = t
    return lookup, dict(pair=pair, symmetries=len(syms), sha256=sha256(dist).hexdigest(), **result)


def run(holdout, bundle, continuations, export):
    require(sys.byteorder == "little", "little endian")
    start = time.monotonic()
    ca, cb = sorted({solved[i] for i in AS}), sorted({solved[i] for i in BS})
    group = [(p,c) for p,c in group_actions() if {p[i] for i in AS} == set(AS)]
    pairs = {(a,b) for a in ca for b in cb}
    orbits = []
    while pairs:
        representative = min(pairs)
        a,b = representative
        orbit = {(c[a],c[b]) for p,c in group}
        require(orbit <= pairs, "pair orbit")
        orbits.append((representative, orbit))
        pairs -= orbit
    with tempfile.TemporaryDirectory(prefix="fto-cross-palette-") as td:
        d = Path(td)
        lookups, reports, routes = [], [], []
        if export:
            export.mkdir(parents=True, exist_ok=False)
            (export / "sites").write_bytes(bytes(AS) + bytes(BS))
        for j,(pair, orbit) in enumerate(orbits):
            sub = d / str(j); sub.mkdir()
            lookup, report = build(pair, sub, export / str(j) if export else None)
            lookups.append(lookup); reports.append(report)
            for a,b in sorted(orbit):
                p,c = next((p,c) for p,c in group if (c[a],c[b]) == pair)
                routes.append((j,a,b,p,c))
        if export:
            corners = sorted(corner_tree())
            ci = {v:i for i,v in enumerate(corners)}
            with (export / "routes").open("wb") as f:
                for j,a,b,p,c in routes:
                    f.write(bytes((j,a,b)))
                    array("H", (ci[bytes(c[v[p[i]]] for i in range(24))]
                                for v in corners)).tofile(f)
                    for sites in (AS, BS):
                        perm = [sites.index(p[i]) for i in sites]
                        f.write(bytes(MI[mask_image(v,perm)] for v in MASKS))
                (export / "manifest.json").write_text(json.dumps(dict(
                    format="cross-palette-v1", pairs=[list(p) for p,o in orbits],
                    symmetry_counts=[r["symmetries"] for r in reports],
                    routes=len(routes), tables=reports),indent=2)+"\n")
        def score(s):
            return max(lookups[j](bytes(c[s[p[i]]] for i in range(60))) for j,a,b,p,c in routes)
        # Compare against the existing corner/full-palette projection.
        rawcs = array("H"); rawcs.frombytes((bundle/"corner-sym-u16le.bin").read_bytes())
        dist = (bundle/"distance-u8.bin").read_bytes()
        sp = (bundle/"palette-site-u8.bin").read_bytes()
        sc = (bundle/"palette-colour-u8.bin").read_bytes()
        side = (bundle/"side-action-u8.bin").read_bytes()
        corners = sorted(corner_tree()); ci = {v:i for i,v in enumerate(corners)}
        cs = [rawcs[i*288:(i+1)*288] for i in range(11520)]
        reps = [i for i,row in enumerate(cs) if min(row)==i]
        rid = {v:i for i,v in enumerate(reps)}
        ties = [[g for g,v in enumerate(row) if v==min(row)] for row in cs]
        colors = sorted({solved[i] for i in AS})
        def joint(s):
            h = 0
            for t in (s, bytes(side[60+s[side[i]]] for i in range(60))):
                c = ci[t[:24]]
                v = [colors.index(t[i]) for i in AS]
                low = min(colour_rank(tuple(sc[4*g+v[sp[12*g+j]]] for j in range(12)))
                          for g in ties[c])
                h = max(h, dist[rid[min(cs[c])]*369600+low])
            return h
        raw = bytes.fromhex("".join(holdout.read_text().split()))
        require(len(raw)%61 == 0, "holdout rows")
        rng = random.Random(230904)
        starts = [raw[offset:offset+60] for offset in range(0,len(raw),61)]
        if continuations:
            expanded = []
            for offset,s in zip(range(0,len(raw),61),starts):
                last = raw[offset+60]
                for _ in range(continuations):
                    t, prev = s, last
                    for _ in range(4):
                        m = rng.choice([m for m in range(16) if m%8 != prev%8])
                        t,prev = step(t,moves[m]),m
                    expanded.append(t)
            starts = expanded
        counts = Counter(); extra = Counter()
        for s in starts:
            a,b = joint(s),score(s)
            counts[(a,b)] += 1
            for k in range(6,13):
                extra[k] += a <= k < b
        if export:
            (export / "holdout-cross").write_bytes(bytes(score(s) for s in starts))
        result = dict(orbits=[dict(representative=p, size=len(o)) for p,o in orbits],
                      tables=reports, holdout_rows=len(starts),
                      continuations_per_row=continuations,
                      joint_vs_cross={f"{a},{b}":n for (a,b),n in sorted(counts.items())},
                      extra_cuts={str(k):v for k,v in sorted(extra.items())},
                      seconds=round(time.monotonic()-start,3),
                      scope="Exact projected distances; holdout fixed-prefix states only. No full-state coverage.")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--holdout", type=Path, required=True)
    p.add_argument("--joint-bundle", type=Path, required=True)
    p.add_argument("--continuations", type=int, default=0,
                   help="four-turn random continuations per frozen prefix instead of the prefix itself")
    p.add_argument("--export", type=Path, help="write a fresh native lookup bundle")
    p.add_argument("--output", type=Path, required=True)
    a=p.parse_args()
    require(not a.output.exists(), "fresh output")
    require(0 <= a.continuations <= 32, "continuation limit")
    result=run(a.holdout,a.joint_bundle,a.continuations,a.export)
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="tables"},indent=2))
