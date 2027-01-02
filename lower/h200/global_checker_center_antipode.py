"""Construct a legal full-state test with the centre-pair projection antipode."""
import argparse
import json
from pathlib import Path
from global_checker_face_transversal import (
    build_transversals, evaluate, inverse_word, member, sift)
from family_wave_mixed_incidence_verify import AS, BS
from model import identity, moves, solved, step, parity, play, require
from audit_rows import native_end, physical_maps, physical_play
from positive import convert, stickers32

ROOT = Path(__file__).resolve().parent / "results/family-wave"

def construct():
    source = json.loads((ROOT / "center-checkpoint-witness.json").read_text())
    projection = json.loads((ROOT / "center-pair-labelled.json").read_text())
    f = bytes.fromhex(projection["physical_farthest"])
    gens = list(moves[:8])
    words = [[i] for i in range(8)]
    def expand(r):
        return [m for i in r for m in
                (words[i-1] if i > 0 else [v ^ 8 for v in reversed(words[-i-1])])]
    for r in source["strong_recipes"][8:]:
        gens.append(evaluate(r, gens))
        words.append(expand(r))
    tables, _ = build_transversals(gens)
    p = list(identity)
    for sites in (AS, BS):
        for c in sorted({solved[i] for i in sites}):
            dest = [i for i in sites if f[i] == c]
            src = [i for i in sites if solved[i] == c]
            require(len(dest) == len(src), "palette")
            for i, k in zip(dest, src):
                p[i] = k
    p = bytes(p)
    for sites in (AS, BS):
        if parity([p[i] for i in sites]):
            q = bytearray(p)
            i, k = next((i,k) for i in sites for k in sites
                        if i < k and solved[p[i]] == solved[p[k]])
            q[i], q[k] = q[k], q[i]
            p = bytes(q)
    require(member(p, tables), "legal permutation")
    _, w, level = sift(p, tables)
    recipe = inverse_word(w)
    require(level == 60 and evaluate(recipe, gens) == p, "sift")
    path = expand(recipe)
    state = step(solved, p)
    require(state[:36] == solved[:36] and state[36:] == f[36:], "projection")
    require(play(solved, path) == native_end(solved, path) == state, "native replay")
    physical = physical_play(stickers32.SOLVED, path, physical_maps())
    require(convert.project(physical) == state, "sticker replay")
    return state, path, physical

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    state, path, physical = construct()
    a.output.mkdir(parents=True, exist_ok=True)
    (a.output / "case.tsv").write_text("center-antipode\t" + state.hex() + "\t" +
                                      "".join(format(m,"x") for m in path) + "\n")
    (a.output / "stickers.txt").write_text("".join(map(str,physical)) + "\n")
    print(json.dumps(dict(turns=len(path), state=state.hex(),
                          scope="legal centre-projection antipode only")))
