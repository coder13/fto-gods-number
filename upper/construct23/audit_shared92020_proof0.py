"""Link the supplied first-body Lean source to the pinned physical replay.

This checks packed data and provenance, without rerunning the large kernel
computation. The source's theorem is independent of the native mask.
"""
from pathlib import Path
import hashlib, json, re
from emit_shared92020 import load, D

def sha(x): return hashlib.sha256(x).hexdigest()

def main():
    _,bodies,words=load()
    p=D/"proof0"
    meta=json.loads((p/"result.json").read_text())
    source=(p/"Family.lean").read_bytes()
    assert sha(source)==meta["lean"]
    text=source.decode()
    base=int(re.search(r"def base : State := readSite (0x[0-9a-f]+)",text)[1],16).to_bytes(60,"little")
    assert base[24:].hex()==bodies[0]==meta["body"]
    goals=int(re.search(r"def goals : Nat := (0x[0-9a-f]+)",text)[1],16).to_bytes(11520,"little")
    packed=re.search(r"def turns : List Nat := \[(.*?)\]",text,re.S)[1]
    turns=[int(h,16).to_bytes(11520,"little") for h in re.findall(r"0x[0-9a-f]+",packed)]
    assert len(turns)==23
    canonical=["FTO1 "+bodies[0]]
    for i in range(11520):
        goal,word=words[0,i]
        assert goals[i]==goal
        assert [col[i] for col in turns]==word+[255]*(23-len(word))
        canonical.append("".join(format(m,"x") for m in word))
    assert sha(("\n".join(canonical)+"\n").encode())==meta["sha256"]
    report={"body":bodies[0],"lanes":11520,"packed_columns":24,
            "lean_sha256":sha(source),"canonical_sha256":meta["sha256"],
            "scope":"Packed source linked to all native-replayed words. Large Lean kernel computation was checked by coordinator, not rerun here."}
    (p/"audit.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)
if __name__=="__main__": main()
