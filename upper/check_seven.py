"""Cross-check the 11-label shortest anchored depths, using independent coordinates."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from struct import iter_unpack

from families import M, orbits
from return_keys import RECORD, read


def main(limit,prepare=False):
    native=Counter()
    out=Path('seven' if limit==7 else 'eight')
    out.mkdir(exist_ok=True)
    if not (out/'native-key.bin').exists():
        (out/'native-key.bin').symlink_to('../native-key.bin')
    for k in range(1,12):
        best={}
        anchors={}
        for prefix in ('',f'ret{limit}-'):
            for b,(a,w,f) in read(f'{prefix}key{k}-12.bin').items():
                depth=(w.bit_length()-1)//4
                assert w>>(4*depth)==1 and depth<=12
                if depth<best.get(b,13):
                    best[b]=depth
                    anchors[b]=(a,w,f)
        with (out/f'key{k}-12.bin').open('wb') as dst:
            for b in sorted(anchors):
                dst.write(RECORD.pack(b,*anchors[b]))
        native.update(best.values())
    if prepare:
        print('native only',sorted(native.items()),'total',sum(native.values()))
        return
    gpu=Counter()
    weighted=Counter()
    prefix='seven' if limit==7 else 'open-eight'
    with open(f'{prefix}-repeat-away-counts12-96.bin','rb') as f:
        for mask,w,_ in orbits():
            data=f.read(16*M)
            assert len(data)==16*M
            if mask!=526334:
                continue
            hist=Counter(d for a,b,c,d in iter_unpack('<4I',data) if d<=12)
            gpu.update(hist)
            weighted.update({d:w*n for d,n in hist.items()})
        assert not f.read(1)
    assert native==gpu
    for d in sorted(native):
        print('depth',d,'native',native[d],'GPU',gpu[d],'weighted',weighted[d])
    print('through eleven',sum(native.values())-native[12],'through twelve',sum(native.values()))
    print('weighted through eleven',sum(weighted.values())-weighted[12],
          'weighted through twelve',sum(weighted.values()))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--limit',type=int,choices=[7,8],default=7)
    parser.add_argument('--prepare',action='store_true',help='write native primaries before GPU counts are available')
    args=parser.parse_args()
    main(args.limit,args.prepare)
