"""Deterministic positive-only panel combining a center antipode with random corner/edge actions."""
import argparse
import json
import random
from pathlib import Path
from global_checker_center_antipode import ROOT
from global_checker_face_transversal import (
    build_transversals, evaluate, inverse_word, member, sift, mul)
from family_wave_mixed_incidence_verify import AS, BS
from model import identity, moves, solved, step, parity, play, require
from audit_rows import native_end, physical_maps, physical_play
from positive import convert, stickers32


def panel(count):
    source = json.loads((ROOT / "center-checkpoint-witness.json").read_text())
    f = bytes.fromhex(json.loads((ROOT / "center-pair-labelled.json").read_text())["physical_farthest"])
    gens = list(moves[:8])
    words = [[i] for i in range(8)]
    def expand(r):
        return [m for i in r for m in
                (words[i-1] if i > 0 else [v ^ 8 for v in reversed(words[-i-1])])]
    for r in source["strong_recipes"][8:]:
        gens.append(evaluate(r, gens))
        words.append(expand(r))
    tables, _ = build_transversals(gens)
    geo = physical_maps()
    for seed in range(count):
        rng = random.Random(seed)
        walk = identity
        for _ in range(20):
            walk = mul(walk, rng.choice(moves))
        p = list(walk[:36]) + list(identity[36:])
        for sites in (AS, BS):
            for c in sorted({solved[i] for i in sites}):
                dest = [i for i in sites if f[i] == c]
                src = [i for i in sites if solved[i] == c]
                require(len(dest) == len(src), "palette")
                for i, k in zip(dest, src):
                    p[i] = k
        # Swapping equal-colour sources preserves the visible state.
        variants = [p]
        for sites in (AS, BS):
            out = []
            i,k = next((i,k) for i in sites for k in sites
                       if i < k and solved[p[i]] == solved[p[k]])
            for q in variants:
                out.append(q)
                t=q.copy()
                t[i],t[k]=t[k],t[i]
                out.append(t)
            variants=out
        p = next((bytes(q) for q in variants if member(bytes(q), tables)), None)
        require(p is not None, "legal center assignment")
        _, w, level = sift(p,tables)
        recipe=inverse_word(w)
        require(level == 60 and evaluate(recipe,gens)==p, "sift")
        path=expand(recipe)
        state=step(solved,p)
        require(state[36:]==f[36:] and play(solved,path)==native_end(solved,path)==state, "native")
        physical=physical_play(stickers32.SOLVED,path,geo)
        require(convert.project(physical)==state, "physical")
        # The CPU solver fixes its first corner. Save the original state and
        # path, and send the physically rotated input separately.
        for r in stickers32.frames():
            raw=step(physical,r)
            if convert.project(raw)[:4]==solved[:4]:
                break
        else:
            raise ValueError("no normalized frame")
        yield seed,state,path,raw


if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--count",type=int,default=12)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    with (a.output/"cases.tsv").open("w") as cases, (a.output/"stickers.txt").open("w") as stickers:
        for seed,state,path,raw in panel(a.count):
            cases.write(f"center-{seed}\t{state.hex()}\t{''.join(format(m,'x') for m in path)}\n")
            stickers.write("".join(map(str,raw))+"\n")
