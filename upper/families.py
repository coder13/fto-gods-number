"""Count the actual unfilled positions in each family of right A orbits."""
from pathlib import Path
from struct import iter_unpack, unpack
import sys

M = 369600
corner = 11520
families = (1, 526334, 133691392)


def orbits():
    with open('anchors.bin','rb') as table:
        assert unpack('<I',table.read(4))[0] == 0x414e4331
        table.seek(4*(3+24*16))
        for _ in range(27):
            weight, *labels = unpack('<82I',table.read(328))
            mask = sum(1<<j for j in set(labels))
            assert mask in families
            yield mask, weight, sum(76929280 >> j & 1 for j in labels)


def report(file):
    values = {m:[0]*6 for m in families}
    with open(file,'rb') as data:
        for m, w, d in orbits():
            buf = data.read(16*M)
            assert len(buf) == 16*M
            n = h = complete = 0
            for a, _, b, _ in iter_unpack('<4I',buf):
                n += a
                h += b
                complete += a == 0
            v = values[m]
            v[0] += 1
            v[1] += M*w*corner*81
            v[2] += n*w
            v[3] += M*w*corner*d
            v[4] += h*w
            v[5] += complete
        assert not data.read(1)
    assert sum(v[1] for v in values.values()) == 158645329920000
    assert sum(v[3] for v in values.values()) == 51387291648000
    print(Path(file).name)
    for m,(k,t,n,u,h,c) in values.items():
        assert k == bin(m).count('1')
        print('labels',k,'total',t,'left',n,'ten_total',u,'ten_left',h,
              'full_keys',c,'keys',k*M)
    print('left',sum(v[2] for v in values.values()),'ten_left',sum(v[4] for v in values.values()))


if __name__=='__main__':
    for name in sys.argv[1:]:
        report(name)
