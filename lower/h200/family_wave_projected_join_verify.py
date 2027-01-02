"""Independently reconstruct projected joins and replay both puzzle models."""
import argparse
import json
from pathlib import Path

import single_target as single
from extend23 import check
from family_wave_body_multipath import decode
from family_wave_body_pilot_audit import sha, unpack as gunzip
from family_wave_projected_join import corner_maps, recover
from model import corner_tree, group_actions, play, require, step
from six_mixed_witnesses import unpack


def main():
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("--exclude", action="append", type=Path, default=[])
    a = p.parse_args()
    report = json.loads((a.directory/"report.json").read_text())
    raw = gunzip(a.directory/"witnesses.tsv.gz")
    require(sha(raw) == report["witnesses_sha256"], "digest")
    require([sha(gunzip(p)) for p in a.exclude] == report["exclusion_sha256"], "exclusions")
    excluded = {bytes.fromhex(l.split()[1]) for path in a.exclude
                for l in gunzip(path).decode().splitlines()}
    target = bytes.fromhex(report["target"])
    variants = single.variants(target)
    _, colours, _ = corner_maps(target, variants)
    group = group_actions()
    corners = corner_tree()
    seen = set()
    def image(x,g):
        p,c = group[g]
        return step(c, step(x,p))
    for line in raw.decode().splitlines():
        key,x,w,f,left,right = line.split()
        x = bytes.fromhex(x)
        left = list(map(int,left.split(",")))
        right = list(map(int,right.split(",")))
        v,g,h,dl,wl = left
        _,_,j,dr,wr = right
        require(sha(x)==key and key not in seen and x not in excluded and
                x[24:]==target[24:] and x[:24] in corners, "target")
        psite = variants[v][1]
        variant = step(colours[v], step(x, psite))
        r,l = unpack(wl,dl)
        s,u = unpack(wr,dr)
        lhs = image(image(play(step(variant,r),l),g),h)
        rhs = image(play(step(single.solved,s),u),j)
        require(lhs==rhs, "full-site join")
        sol = recover(target,variants[v],left,right)
        require(sol==decode(w), "reconstruction")
        check(x,sol)
        seen.add(key)
    require(len(seen)==report["new_vs_snapshot"], "count")
    print(json.dumps(dict(verified=len(seen))))


if __name__ == "__main__":
    main()
