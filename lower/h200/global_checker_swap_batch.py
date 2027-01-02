"""Generate an A-continuation certificate from a packed B source."""
import argparse
from pathlib import Path
import re


def transform(source):
    head, sep, tail = source.partition("theorem covered ")
    if not sep or head.count("import Fto.Lower.GlobalCheckerBatch") != 1:
        raise ValueError("unexpected packed source")
    match = re.search(r"exact coverLane (\d+) (\d+) u v d "
                      r"\(by decide\) \(by decide\) same (\(oneTurn \d+\)|\(fromTests .*?\)) i w",
                      tail)
    if not match:
        raise ValueError("unsupported packed proof")
    n = re.match(r"\(i : Fin (\d+)\)", tail)
    r = re.search(r"Fto\.Orbit\.frame (\d+)", tail)
    if not n or not r:
        raise ValueError("missing lane or frame")
    end = re.search(r"\nend [A-Za-z0-9_]+\s*$", tail)
    if not end:
        raise ValueError("missing namespace end")
    head = head.replace("import Fto.Lower.GlobalCheckerBatch",
                        "import Fto.Lower.GlobalCheckerSwap")
    head = head.replace("open Fto.Lower.GlobalCheckerBatch",
                        "open Fto.Lower.GlobalCheckerBatch Fto.Lower.GlobalCheckerSwap")
    return (head + f"""theorem covered (i : Fin {n[1]}) (w : List Shift) :
    within (run (swap (run (Fto.Orbit.frame {r[1]})
      (Fto.Lower.FamilyWaveOffsets.decode i.val u))) (w.map move)) 23 := by
  exact coverLaneA {match[1]} {match[2]} u v d w (by decide) (by decide) same {match[3]} i
""" + tail[end.start():])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    result = transform(a.source.read_text())
    with a.output.open("x") as f:
        f.write(result)
