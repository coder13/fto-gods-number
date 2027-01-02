"""Upper bound on the frozen edge-factor region followed by arbitrary moves."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    a=parser.parse_args()
    if a.output.exists():
        raise ValueError("fresh output required")
    def read(path,field):
        return json.loads((HERE/path).read_text())[field]
    edge=read("results/nested-factors-v1/edge-hist.json","histogram")
    middle=read("results/edge-capacity-v1/depth16.json","pair_cost_hist")
    centers=read("results/nested-factors-v1/center-conjugates.json","hist")
    corner=[(0,1),(9,16),(18,208)]
    def cap(b):
        return sum(ne*nv*nk for e,ne in enumerate(edge)
                   for hist in (middle,centers) for v,nv in enumerate(hist)
                   for k,nk in corner if e+v+k<=b)
    n=654336112126691174304
    rows=[]
    for s in range(4):
        c=sum(16**j * cap(23-j) for j in range(s+1))
        rows.append(dict(max_trailing_moves=s,fixed_frame_upper=c,
                         class_fraction_upper=min(1,c/n)))
    result=dict(full_symmetry_classes=n,rows=rows,
                budget_caps={str(b):cap(b) for b in range(20,24)},
                scope="One shortest outer edge path, one edge-fixing middle of "
                      "length <=16 or the frozen center-conjugate bank, one of "
                      "225 corner paths, then at most s arbitrary moves. "
                      "All products and words are overcounted; no unrestricted bound.")
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
