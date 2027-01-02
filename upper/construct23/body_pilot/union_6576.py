"""Reconcile external experimental receipts with the final direct body by raw state."""
from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import play,frames
from extend23 import check
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=HERE/'body6576'
    targets=dict(l.split() for l in (p/'targets.tsv').read_text().splitlines())
    direct={}
    for n in ('reused.tsv','words.tsv','retry15.tsv','retry90.tsv','retry300.tsv'):
        d=dict(l.split() for l in (p/n).read_text().splitlines())
        assert not direct.keys()&d.keys();direct.update(d)
    assert targets.keys()==direct.keys() and len(direct)==11520
    seen=set();details={}
    for file in sorted((HERE/'external-reconcile').glob('*.tsv')):
        matched=set()
        for line in file.read_text().splitlines():
            k,raw,w=line.split()
            s=bytes.fromhex(raw);assert sha(s)==k
            if k not in targets:continue
            assert targets[k]==raw
            v=tuple(int(c,16) for c in w)
            assert len(v)<=23 and play(s,v) in frames
            check(s,v);matched.add(k)
        seen.update(matched)
        details[file.name]=dict(sha256=sha(file.read_bytes()),raw_matches=len(matched),
                                 additional_to_direct=len(matched-direct.keys()))
    print(json.dumps(dict(direct=len(direct),external_distinct=len(seen),
        overlap=len(seen&direct.keys()),additional=len(seen-direct.keys()),
        final_union=len(set(direct)|seen),files=details,
        scope='Raw full-state equality against the completed body; external files are frozen copies.'),indent=2))
if __name__=='__main__':main()
