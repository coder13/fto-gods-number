"""Replay the fixed center-antipode panel and its positive solution certificates."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from global_checker_center_antipode_panel import panel
from audit_rows import extra_rows
from single_target import check_solution, fmt
from model import require


def audit(count, search=None, certificates=None):
    rows=[]
    supplied = Path(search).read_text().splitlines()[1:] if search else None
    expected = json.loads(Path(certificates).read_text()) if certificates else None
    with TemporaryDirectory() as td:
        case=Path(td)/"case.tsv"
        for seed,state,path,raw in panel(count):
            case.write_text(f"center-{seed}\t{state.hex()}\t{fmt(path)}\n")
            if supplied is not None:
                line=supplied[seed]
                stickers,notation=line.split("\t")
                require(stickers=="".join(map(str,raw)),"search input")
                if not notation:
                    rows.append(dict(seed=seed,state=state.hex(),status="unknown"))
                    continue
                words=dict(extra_rows([line],state[24:]))
                w=words[state[:24].hex()]
            else:
                row=expected[seed]
                require(row["seed"]==seed and row["state"]==state.hex(),"certificate target")
                if row["status"]=="unknown":
                    rows.append(row)
                    continue
                w=[int(c,16) for c in row["solution"]]
            result=check_solution(case,w,23)
            rows.append(dict(seed=seed,state=state.hex(),status="solved",
                             solution=result["solution"],turns=result["turns"],frame=result["frame"]))
    if expected is not None:
        require(rows==expected,"certificate replay differs")
    return rows

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--count",type=int,default=12)
    g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--search")
    g.add_argument("--certificates")
    ap.add_argument("--output")
    a=ap.parse_args()
    rows=audit(a.count,a.search,a.certificates)
    if a.output:
        Path(a.output).write_text(json.dumps(rows,indent=2)+"\n")
    print(json.dumps(dict(cases=len(rows),solved=sum(r["status"]=="solved" for r in rows),
                          turns=[r.get("turns") for r in rows])))
