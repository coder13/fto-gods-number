"""Build legal full-state candidates combining distant projections.

The shared straight-line certificate is over the eight native face turns.
Distances are projection distances to the set of solved frames, not a
full-state distance claim.
"""
import argparse
import hashlib
import json
from itertools import combinations, product
from pathlib import Path

from model import identity, moves, solved, step, require
from global_checker_face_transversal import (
    chain, build_transversals, evaluate, inverse_word, sift, member)
from global_checker_cost_pdb import corner_graph, distances

ROOT = Path(__file__).resolve().parent / "results/family-wave"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build():
    gens, recipes = chain(moves[:8])
    for i in range(8, len(gens)):
        require(evaluate(recipes[i], gens[:i]) == gens[i], "strong recipe")
    tables, _ = build_transversals(gens)
    ci, arcs, goals = corner_graph()
    cd = distances(arcs, goals, [1]*16)
    corners = sorted(s for s, i in ci.items() if cd[i] == 6)
    # A representative physical permutation for each corner colouring.
    reps = {solved[:24]: identity}
    queue = [identity]
    for p in queue:
        for m in moves:
            q = step(p, m)
            c = step(solved, q)[:24]
            if c not in reps:
                reps[c] = q
                queue.append(q)
    require(len(reps) == len(ci), "corner representatives")
    center = bytes.fromhex(json.loads((ROOT/"center-pair-labelled.json").read_text())
                           ["physical_farthest"])[36:]
    edge = bytes(24+int(c,16) for c in json.loads(
        (ROOT/"edge-distance-projection.json").read_text())["farthest_edge"])
    palettes = [{36+3*f+j for f in side for j in range(3)}
                for side in ((0,1,2,5),(3,4,6,7))]
    records = []
    for c in corners:
        state = c + edge + center
        p = list(reps[c][:24]) + [solved.index(x,24,36) for x in edge]
        for i in range(36,60):
            sites = next(z for z in palettes if i in z)
            p.append(next(j for j in sorted(sites) if solved[j] == state[i] and j not in p))
        swaps = [[(i,j) for i,j in combinations(sorted(z),2) if state[i] == state[j]]
                 for z in palettes]
        found = None
        for a,b in product(*swaps):
            q = p.copy()
            for i,j in (a,b):
                q[i],q[j] = q[j],q[i]
            q = bytes(q)
            if member(q,tables):
                found = q
                break
        require(found is not None and step(solved,found) == state, "legal full state")
        residue, reduction, level = sift(found,tables)
        require(level == 60 and residue == identity, "sift")
        recipe = inverse_word(reduction)
        require(evaluate(recipe,gens) == found, "target recipe")
        records.append({"state":state.hex(), "permutation":found.hex(),
                        "recipe":recipe, "corner_distance":6})
    return {"sources":{name:digest(ROOT/name) for name in
                       ("center-pair-labelled.json","edge-distance-projection.json")},
            "native_generator_count":8, "strong_recipes":recipes,
            "projection_distances":{"center":12,"edge":11,"corner":6},
            "records":records}


def verify(data):
    require(data["native_generator_count"] == 8, "generator count")
    for name, sha in data["sources"].items():
        require(digest(ROOT/name) == sha, "source hash")
    gens = list(moves[:8])
    recipes = data["strong_recipes"]
    require(recipes[:8] == [None]*8, "original generators")
    for r in recipes[8:]:
        require(all(0 < abs(i) <= len(gens) for i in r), "recipe reference")
        gens.append(evaluate(r,gens))
    ci, arcs, goals = corner_graph()
    cd = distances(arcs, goals, [1]*16)
    center = bytes.fromhex(json.loads((ROOT/"center-pair-labelled.json").read_text())
                           ["physical_farthest"])[36:]
    edge = bytes(24+int(c,16) for c in json.loads(
        (ROOT/"edge-distance-projection.json").read_text())["farthest_edge"])
    seen = set()
    for row in data["records"]:
        s = bytes.fromhex(row["state"])
        p = evaluate(row["recipe"],gens)
        require(p.hex() == row["permutation"] and step(solved,p) == s, "state recipe")
        require(s[24:36] == edge and s[36:] == center, "projection source")
        require(cd[ci[s[:24]]] == 6 and s not in seen, "corner distance or duplicate")
        seen.add(s)
    return len(seen)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file",type=Path)
    ap.add_argument("--verify",action="store_true")
    a = ap.parse_args()
    if a.verify:
        print("Verified",verify(json.loads(a.file.read_text())),"legal states")
    else:
        data = build()
        print("Verified",verify(data),"legal states")
        a.file.write_text(json.dumps(data,separators=(",",":"))+"\n")
