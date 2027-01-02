"""Optimistic capacity bound for the outer-edge / short-middle architecture."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from model import allow, moves, require

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--half-depth", type=int, choices=(6, 7, 8), default=6)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    require(not a.output.exists(), "fresh output")
    maps = [sum((m[i]-24) << (4*j) for j, i in enumerate(range(24,36)))
            for m in moves]
    # Check every local reduction or commuting swap on full labelled sites.
    from model import identity, play
    alphabet = range(16)
    def rank(w):
        return len(w), tuple((m % 8, m // 8) for m in w)
    for x in alphabet:
        for y in alphabet:
            if allow[16*x+y]:
                continue
            if x % 8 == y % 8:
                replacements = [()] + [(z,) for z in alphabet]
                require(any(play(identity, (x,y)) == play(identity, w) and rank(w) < rank((x,y))
                            for w in replacements), "same-face reduction")
            else:
                require(play(identity, (x,y)) == play(identity, (y,x)) and
                        rank((y,x)) < rank((x,y)), "commuting reduction")
    data = "\n".join(map(str, [a.half_depth] + maps + list(allow)))
    with tempfile.TemporaryDirectory(prefix="fto-edge-capacity-") as tmp:
        exe = Path(tmp)/"capacity"
        source = ("global_checker_edge_capacity8.cpp" if a.half_depth == 8
                  else "global_checker_edge_capacity.cpp")
        subprocess.run(["c++", "-O3", "-std=c++17", str(HERE/source),
                        "-o", str(exe)], check=True)
        native_data = "\n".join(map(str, maps + list(allow))) if a.half_depth == 8 else data
        result = json.loads(subprocess.check_output([exe], input=native_data, text=True))
    if a.half_depth == 6:
        require(result["halves"] == 6295329 and result["buckets"] == 748965 and
                sum(result["pair_cost_hist"]) == 449906688 + 6295329, "pair control")
    if a.half_depth == 8:
        require(result["short_halves"] == 81387297 and result["depth8_paths"] == 970804224,
                "depth-eight control")
    result["half_depth"] = a.half_depth
    edge = json.loads((HERE/"results/nested-factors-v1/edge-hist.json").read_text())["histogram"]
    center = json.loads((HERE/"results/nested-factors-v1/center-conjugates.json").read_text())["hist"]
    # Overcount all short middle words by matching half pairs, including
    # duplicate spellings and identity. The separate A bank is also counted
    # with overlap. Neither overcount can invalidate the upper bound.
    middle = result["pair_cost_hist"]
    k = ((0, 1), (9, 16), (18, 208))
    def cap(hist):
        return sum(ne*nv*nk for e,ne in enumerate(edge) for v,nv in enumerate(hist)
                   for c,nk in k if e+v+c <= 23)
    short = cap(middle)
    extra = cap(center)
    raw = 11520 * 239500800 * 369600**2
    result.update(short_middle_capacity_upper=short, extra_center_bank_capacity_upper=extra,
                  combined_capacity_upper=short+extra, legal_fixed_frame_states=raw,
                  fraction_upper=(short+extra)/raw,
                  scope="Upper bound for one chosen shortest outer edge path per edge, "
                        f"one edge-fixing middle path of length <={2*a.half_depth} or a member of the "
                        "specified center-conjugate bank, and one of 225 corner paths. "
                        "Half-pair and bank overlaps are deliberately overcounted. "
                        "This is not a bound on unrestricted 23-turn reachability.")
    a.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
