"""Count fixed noncorner orbits directly from the 38 Lean base constants.

Run without arguments for a standalone census. Pass the data directory to
compare both external sets computed by exceptions.rs. No word cache needed.
"""
from hashlib import sha256
from pathlib import Path
from collections import Counter
import re
import sys

from convert import initial, project
from extended_check import transformations
from check_words import SRC


def input_bases(path):
    bases = set()
    for line in path.read_text().splitlines():
        x = project(list(map(int, line)))
        assert x[:24] == initial[:24] and x[24:] not in bases
        bases.add(x[24:])
    return bases


def wide_bases(group,previous,root=None):
    generated=(SRC/'WideList.lean').read_text()
    names=re.search(r'def wide : List Tile := \[(.*)\]',generated)[1].split(', ')
    assert len(names)==12
    extra=set()
    sizes=Counter()
    for name in names:
        data=(SRC/'Tiles'/(name+'.lean')).read_text()
        raw=re.search('def '+name+r' : Tile := ⟨(0x[0-9a-f]+),',data)[1]
        b=int(raw,16).to_bytes(60,'little')
        assert b[:24]==bytes(24)
        orbit={bytes(tail(b[24:])).translate(col) for _,tail,col in group}
        assert b[24:]==min(orbit) and not (orbit & (previous | extra))
        sizes[len(orbit)]+=1
        extra.update(orbit)
    assert len(extra)==2448
    if root is not None:
        assert extra==input_bases(root/'new20-bases.txt')
    print('additional orbits',len(names),'sizes',sorted(sizes.items()))
    combined=previous | extra
    print('total bases',len(combined),'canonical positions',len(combined)*960)
    print('sha256 of expanded base rows', sha256(b''.join(sorted(combined))).hexdigest())


def main():
    wide = '--wide' in sys.argv
    if wide:
        sys.argv.remove('--wide')
    group = transformations()
    names = re.search(r'def tiles : List Tile := \[(.*)\]', (SRC/'TileList.lean').read_text())[1].split(', ')
    assert len(names) == 38
    union = set()
    sizes = Counter()
    if len(sys.argv) > 1:
        root = Path(sys.argv[1])
        extra = input_bases(root/'bases.txt')
        thin = input_bases(root/'thin-bases.txt')
        assert (len(extra),len(thin),len(extra & thin)) == (4980,2952,144)
    types = Counter()
    for name in names:
        data = (SRC/'Tiles'/(name+'.lean')).read_text()
        value = re.search('def '+name+r' : Tile := ⟨(0x[0-9a-f]+),', data)[1]
        b = int(value,16).to_bytes(60,'little')
        assert b[:24] == bytes(24)
        orbit = {bytes(tail(b[24:])).translate(col) for _,tail,col in group}
        assert b[24:] == min(orbit) and not (orbit & union)
        if len(sys.argv) > 1:
            assert not (orbit & extra) or orbit <= extra
            assert not (orbit & thin) or orbit <= thin
            types[orbit <= extra, orbit <= thin] += 1
        sizes[len(orbit)] += 1
        union.update(orbit)
    assert len(union) == 7788
    if len(sys.argv) > 1:
        assert union == extra | thin
        print('ten_label_only',types[True,False], 'few_choices_only',types[False,True],
              'both',types[True,True])
    print('orbits',len(names),'sizes',sorted(sizes.items()))
    print('distinct bases',len(union),'canonical positions',len(union)*960)
    print('sha256 of sorted 36-byte base rows',sha256(b''.join(sorted(union))).hexdigest())
    if wide:
        wide_bases(group,union,root if len(sys.argv)>1 else None)


if __name__ == '__main__':
    main()
