"""Find a legal centre-solved state outside the 12+12 checkpoint products."""
import argparse
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import subprocess
import tempfile

from global_checker_checkpoint import HERE, setup, kernel_lower
from global_checker_face_transversal import (chain, build_transversals, evaluate,
    inverse_word, inv, mul, sift, member)
from family_wave_mixed_incidence_verify import AS, BS
from model import identity, moves, solved, step, require


def candidate(seed):
    gens, recipes=chain(moves[:8])
    for i in range(8,len(gens)):
        require(evaluate(recipes[i],gens[:i])==gens[i], "generator recipe")
    tables,_=build_transversals(gens)
    import random
    from model import parity
    rng=random.Random(seed)
    edge=list(range(24,36))
    rng.shuffle(edge)
    if parity(edge):edge[0],edge[1]=edge[1],edge[0]
    corner=identity
    for _ in range(12):corner=mul(corner,rng.choice(moves))
    p=list(corner[:24])+edge+list(range(36,60))
    found=None
    swaps=[[()] + [(i,j) for i,j in combinations(side,2) if solved[i]==solved[j]]
           for side in (AS,BS)]
    for a,b in product(*swaps):
        q=p.copy()
        for swap in (a,b):
            if swap:
                i,j=swap
                q[i],q[j]=q[j],q[i]
        if member(bytes(q),tables):
            found=bytes(q);break
    require(found is not None, "legal target")
    residue,w,level=sift(found,tables)
    require(level==60 and residue==identity, "sift")
    recipe=inverse_word(w)
    require(evaluate(recipe,gens)==found, "target recipe")
    return found,recipes,recipe


def covered(target, a, b):
    # For permutations x,y, x*y=t iff y=x^-1*t.
    right=set(b)
    return any(mul(inv(x+identity[36:]),target)[:36] in right for x in a)


def run():

    with tempfile.TemporaryDirectory() as td:
        d=Path(td);exe=d/"count";a=d/"q11";b=d/"q12"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_checkpoint.cpp"),
                        "-o",str(exe)],check=True)
        cache=Path("/private/tmp/fto-center-checkpoint-inventories")
        cache.mkdir(exist_ok=True)
        ca,cb=cache/"q11",cache/"q12"
        counts=json.loads(subprocess.check_output([exe,a,b],input=setup(6,6),text=True))
        import shutil
        shutil.copyfile(a,ca)
        shutil.copyfile(b,cb)
        def read(p):
            raw=p.read_bytes()
            require(len(raw)%36==0,"action file")
            return [raw[i:i+36] for i in range(0,len(raw),36)]
        x,y=read(a),read(b)
        require(len(x)==counts["actions_le11"] and len(y)==counts["actions_le12"],
                "inventory sizes")
        for seed in range(1000):
            target,recipes,recipe=candidate(seed)
            if not covered(target,x,y) and not covered(target,y,x) and not covered(target,y,y):
                break
        else:
            raise ValueError("no witness in bounded sample")
    return dict(seed=seed, inventory_sha256=[hashlib.sha256(p.read_bytes()).hexdigest() for p in (ca,cb)],
                state=step(solved,target).hex(),site_permutation=target.hex(),
                strong_recipes=recipes,target_recipe=recipe,
                q11=len(x),q12=len(y),excluded_splits=[[11,12],[12,11],[12,12]],
                scope="Excludes these solved-centre checkpoints only. "
                      "Unrestricted routes remain possible.")


def verify(data, inventory):
    gens=list(moves[:8])
    recipes=data["strong_recipes"]
    require(recipes[:8]==[None]*8, "original generators")
    for r in recipes[8:]:
        require(all(0<abs(i)<=len(gens) for i in r), "generator references")
        gens.append(evaluate(r,gens))
    target=evaluate(data["target_recipe"],gens)
    require(target.hex()==data["site_permutation"] and
            step(solved,target).hex()==data["state"] and
            step(solved,target)[36:]==solved[36:], "legal centre-solved state")
    from audit_rows import physical_maps, physical_play
    from positive import convert, stickers32
    words=[[i] for i in range(8)]
    def expand(r):
        out=[]
        for i in r:
            w=words[abs(i)-1]
            out.extend(w if i>0 else [m^8 for m in reversed(w)])
        return out
    for r in recipes[8:]:
        words.append(expand(r))
    physical=physical_play(stickers32.SOLVED,expand(data["target_recipe"]),physical_maps())
    require(convert.project(physical)==step(solved,target), "independent sticker replay")
    paths=[inventory/"q11",inventory/"q12"]
    require([hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]
            ==data["inventory_sha256"], "inventory hashes")
    def read(p):
        raw=p.read_bytes()
        require(len(raw)%36==0,"inventory format")
        return [raw[i:i+36] for i in range(0,len(raw),36)]
    x,y=map(read,paths)
    require(len(x)==5601 and len(y)==35437, "inventory sizes")
    require(not covered(target,x,y) and not covered(target,y,x) and
            not covered(target,y,y), "checkpoint exclusion")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--verify-inventory",type=Path)
    a=p.parse_args()
    if a.verify_inventory:
        verify(json.loads(a.output.read_text()),a.verify_inventory)
        print("Witness verified")
        raise SystemExit(0)
    out=run()
    a.output.write_text(json.dumps(out,separators=(",",":"))+"\n")
    print("Verified legal state outside both checkpoint products")
