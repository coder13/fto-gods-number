"""Bounded body-projection census using the single-target lifted join."""
import argparse
import json
import subprocess
import tempfile
from array import array
from pathlib import Path
from time import perf_counter

import single_target as single
from extend23 import check
from family_wave_body_multipath import decode, write_rows
from family_wave_body_pilot_audit import sha, unpack as gunzip
from model import (corner_tree, group_actions, identity, play, require, solved,
                   step, undo)
from six_mixed_witnesses import rename_back, unpack


def corner_maps(target, variants):
    corners = sorted(corner_tree())
    ids = {c: i for i, c in enumerate(corners)}
    group = group_actions()
    pure = [c for p,c in group if p == identity]
    result, colours = [], []
    for y, p in variants:
        choices = []
        for pp, c in group:
            if pp != p:
                continue
            z = step(c, step(target, p))
            k, = (k for k in pure if k[z[24]] == 24)
            cc = bytes(k[i] for i in c)
            if step(cc, step(target, p)) == y:
                choices.append(cc)
        require(choices and all(c[:8] == choices[0][:8] for c in choices), "variant colour")
        cc = choices[0]
        inv = array("H", [0]) * len(corners)
        seen = set()
        for i, corner in enumerate(corners):
            image = bytes(cc[corner[p[j]]] for j in range(24))
            k = ids[image]
            require(k not in seen, "corner bijection")
            seen.add(k)
            inv[k] = i
        result.append(inv)
        colours.append(cc)
    return result, colours, corners


def recover(target, variant, left, right):
    v,g,h,dl,wl = left
    _,_,j,dr,wr = right
    r,w = unpack(wl,dl)
    s,u = unpack(wr,dr)
    group = group_actions()
    inv = lambda p: bytes(p.index(i) for i in identity)
    suffix = rename_back(group[g][0], rename_back(group[h][0],
             rename_back(inv(group[j][0]), undo(u))))
    _,p = variant
    return tuple(rename_back(p, rename_back(r, w+suffix)))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("snapshot", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--model", type=Path)
    p.add_argument("--base", type=int, default=8)
    p.add_argument("--left", type=int, default=3)
    p.add_argument("--right", type=int, default=4)
    p.add_argument("--buckets", type=int, default=4)
    p.add_argument("--row-cap", type=int, default=4_000_000)
    p.add_argument("--pair-cap", type=int, default=100_000)
    p.add_argument("--sample-bits", type=int, default=5)
    p.add_argument("--exclude", action="append", type=Path, default=[])
    p.add_argument("--control", action="store_true")
    a = p.parse_args()
    require(0 <= a.base <= 8 and 0 <= a.left <= 3 and 0 <= a.right <= 4 and
            max(a.left,a.right) <= a.base+1 and 1 <= a.buckets <= 32 and
            1 <= a.row_cap <= 32_000_000 and 1 <= a.pair_cap <= 1_000_000 and
            0 <= a.sample_bits <= 8 and a.row_cap << a.sample_bits <= 256_000_000, "bounds")
    a.output.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    raw = gunzip(a.snapshot / "verified.tsv.gz")
    require(sha(raw) == json.loads((a.snapshot/"report.json").read_text())["verified_sha256"],
            "snapshot digest")
    bank = {bytes.fromhex(x) for _,x,_ in (l.split() for l in raw.decode().splitlines())}
    target = solved if a.control else min(bank)
    excluded = set(bank)
    exclusions = []
    for path in a.exclude:
        data = gunzip(path)
        exclusions.append(sha(data))
        for line in data.decode().splitlines():
            key,x,w = line.split()
            state = bytes.fromhex(x)
            require(sha(state) == key, "exclusion key")
            if state[24:] == target[24:]:
                check(state, decode(w))
                excluded.add(state)
    variants = single.variants(target)
    maps, colours, corners = corner_maps(target, variants)
    with tempfile.TemporaryDirectory(prefix="fto-projection-") as tmp:
        tmp = Path(tmp)
        if a.model:
            require(single.digest(a.model) == single.MODEL_SHA, "model digest")
            (tmp/"model").symlink_to(a.model.resolve())
        else:
            single.setup_model(tmp)
        (tmp/"candidate").write_bytes(single.encode(target))
        with (tmp/"corner-maps").open("wb") as f:
            for row in maps:
                f.write(row.tobytes())
        src = (single.HERE/"single_target.cpp").read_text()
        tail = "int main(int argc,char** argv)try{return exact::run(argc,argv);}"
        require(src.count(tail) == 1, "library entry point")
        (tmp/"fto_single_target_library.inc").write_text(src.replace(tail,
            "int unused_single_entry(int argc,char** argv)try{return exact::run(argc,argv);}"))
        exe = tmp/"engine"
        subprocess.run(["c++","-std=c++20","-O3","-pthread","-I",str(tmp),"-I",str(single.HERE),
            str(Path(__file__).with_suffix(".cpp")),"-o",str(exe)],check=True)
        compiled = perf_counter()-start
        run = subprocess.run([str(exe), *map(str,(a.base,a.left,a.right,a.buckets,
                            a.row_cap,a.pair_cap,0 if a.control else a.sample_bits))],
                            cwd=tmp,text=True,capture_output=True,check=True)
        (a.output/"native.log").write_text(run.stdout+run.stderr)
        (a.output/"buckets.tsv").write_bytes((tmp/"buckets.tsv").read_bytes())
        exported = []
        matched = overlap = 0
        for line in (tmp/"matches.tsv").read_text().splitlines():
            i,f,*parts = map(int,line.split())
            require(len(parts)==10 and 0<=i<len(corners), "match format")
            left,right = parts[:5],parts[5:]
            x = corners[i]+target[24:]
            w = recover(target,variants[left[0]],left,right)
            check(x,w)
            matched += 1
            if x in excluded and not a.control:
                overlap += 1
                continue
            exported.append("\t".join((sha(x),x.hex(),"".join(format(m,"x") for m in w) or "-",
                                       str(f),",".join(map(str,left)),",".join(map(str,right)))))
    write_rows(a.output/"witnesses.tsv.gz",sorted(exported))
    result = dict(base=a.base,left=a.left,right=a.right,depth=2*a.base+a.left+a.right,
        requested_buckets=a.buckets,row_cap=a.row_cap,pair_cap=a.pair_cap,
        sample_bits=0 if a.control else a.sample_bits,
        exclusion_sha256=exclusions, matched_corners=matched, overlap=overlap,
        control=a.control,variants=len(variants),target=target.hex(),
        new_vs_snapshot=len(exported),setup_seconds=compiled,wall_seconds=perf_counter()-start,
        witnesses_sha256=sha(gunzip(a.output/"witnesses.tsv.gz")),
        scope="Bounded raw body projection on free-edge buckets only. No exclusion or global "
              "completeness claim. Every exported solution is dual-model replayed.")
    (a.output/"report.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
