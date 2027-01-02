"""Plan or emit contiguous packed chunks from the frozen closure witnesses.

Only explicit word-covered indices are emitted. All other indices remain
obligations. Full generation is optional and does not run Lean.
"""
from pathlib import Path
import argparse, gzip, json, hashlib
D = Path(__file__).with_name("closure180-audit")

def packed(xs):
    return "0x" + bytes(xs)[::-1].hex()

def load():
    bodies = json.loads((D/"benchmark.json").read_text())["groups"]["closure"]
    words = {}
    for line in gzip.decompress((D/"words.tsv.gz").read_bytes()).decode().splitlines():
        t,k,g,w,_ = line.split()
        key = int(t),int(k)
        assert key not in words and len(w) <= 23
        words[key] = int(g),[int(c,16) for c in w]
    return bodies, words

def ranges(words):
    result = []
    for t in range(4):
        ks = sorted(k for u,k in words if u == t)
        start = prev = None
        for k in ks:
            if start is None: start = k
            elif k != prev+1 or k-start == 256:
                result.append((t,start,prev-start+1))
                start = k
            prev = k
        if start is not None: result.append((t,start,prev-start+1))
    return result

def emit(t,offset,count,bodies,words,path):
    assert 0 < count <= 256 and offset+count <= 11520
    rows = [words[t,k] for k in range(offset,offset+count)]
    assert all(0 <= g < 12 and len(w) <= 23 for g,w in rows)
    # body is represented by a bounded readSite value. Corners come from
    # startsN, whose alignment is already kernel-proved.
    body = bytes.fromhex(bodies[t])
    n = int.from_bytes(bytes(24)+body,"little")
    words_padded = [bytes(w).ljust(23,b"\xff") for _,w in rows]
    ns = f"Fto.Construct23.ClosureRangeT{t}O{offset}N{count}"
    text = [f"import FixedBodyCriterion\nnamespace {ns}",
            "open Fto Fto.Sliced Fto.Construct23.FixedBodyCriterion",
            "set_option maxHeartbeats 100000000", "set_option maxRecDepth 8192",
            f"def body : State := readSite {hex(n)}",
            f"def B : Batch := ⟨{count}, startsN body {offset} {count},",
            f"  {packed(g for g,_ in rows)}, [" + ",".join(packed(col) for col in zip(*words_padded)) + "]⟩",
            "theorem valid : good B = true := by decide +kernel",
            "def certificate : RangeBatch body 23 := {",
            f"  offset := {offset}",
            "  batch := B",
            "  valid := ⟨valid, by decide +kernel⟩",
            "  start_eq := rfl",
            "  count_le := by decide",
            "  end_le := by decide",
            "  bound := by intro p; exact Nat.mod_lt _ (by decide)",
            "}",
            "#print axioms certificate", f"end {ns}"]
    path.write_text("\n".join(text)+"\n")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--plan",action="store_true")
    p.add_argument("--task",type=int,choices=range(4))
    p.add_argument("--offset",type=int,default=0)
    p.add_argument("--count",type=int,default=4)
    p.add_argument("--out",type=Path,required=True)
    a = p.parse_args()
    bodies,words = load()
    plan = ranges(words)
    if a.plan:
        assert sum(n for _,_,n in plan)==len(words)
        a.out.write_text(json.dumps(plan,indent=2)+"\n")
        print("planned",len(plan),"chunks",len(words),"lanes")
    else:
        assert a.task is not None
        emit(a.task,a.offset,a.count,bodies,words,a.out)

if __name__ == "__main__": main()
