"""Check the projection lists used by JoinProof against single-ae.txt.

This checks the interface to Lean. The kernel proves the intersection
implication without assuming either Python script is correct.
"""
from collections import defaultdict
from pathlib import Path
import re
from check_words import SRC
from convert import project
from join_data import A, B, action, part, key, rings


def main():
    text = (SRC/'JoinData.lean').read_text()
    body = text.split('def buckets : Array Nat := #[')[1].split(']')[0]
    buckets = [int(x,16) for x in re.findall(r'0x[0-9a-f]+', body)]
    bound = int(re.search(r'maxBucket := (\d+)', text)[1])
    assert len(buckets) == 509
    right = defaultdict(set)
    for i, bucket in enumerate(buckets):
        for _ in range(bound):
            if not bucket:
                break
            k = bucket % (1 << 48)
            v = bytes(45) + ((bucket >> 48) % (1 << 120)).to_bytes(15,'little')
            assert k % 509 == i and v not in right[k] and v == part(v,B)
            right[k].add(v)
            bucket >>= 168
        assert not bucket
    group = list(action())
    left = set()
    for x in re.findall(r'def row\d+ : Row := ⟨(0x[0-9a-f]+),',text):
        s = int(x,16).to_bytes(60,'little')
        for _,_,keep,p,c in group:
            if keep:
                u = bytes(p(s)).translate(c)
                left.add((key(u,0),part(u,A)))
    raw = [project(list(map(int,line))) for line in Path('single-ae.txt').read_text().splitlines()]
    assert len(left) == len(raw) == 6660
    assert left == {(key(u,0),part(u,A)) for u in raw}
    assert sum(map(len,right.values())) == len(raw)
    p,c = next((p,c) for _,_,keep,p,c in group if not keep)
    checked=0
    shifts=[]
    for e in range(81):
        tr = bytearray(range(256))
        for j,n in enumerate(rings[1]):
            tr[n] = rings[1][j//3*3 + (j+e//3**(j//3))%3]
        shifts.append(bytes(tr))
    for u in raw:
        v=bytes(p(u)).translate(c)
        b=part(v,B)
        k=key(v,1)
        assert b in right[k]
        right[k].remove(b)
        for tr in shifts:
            assert key(v.translate(tr),1) == k
            checked+=1
    assert not any(right.values())
    print('raw left projections',len(left),'right edge keys',len(right))
    print('checked right arrangements',checked,'max bucket length',bound)


if __name__=='__main__':
    main()
