"""Combine body-fixed corner actions from two cancelling center cycles."""
import argparse
from collections import defaultdict, Counter
import json
from pathlib import Path
from universal_corners import HERE, identity, solved, play, undo, word, fmt, simplify, check

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--single', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--compare', type=Path)
    args = ap.parse_args()
    base = [word(s) for s in (HERE/'corner-loops/loops.tsv').read_text().splitlines()]
    bycent = defaultdict(list)
    for i,w in enumerate(base):
        p = play(identity,w)
        bycent[bytes(p.index(j) for j in range(36,60))].append(i)
    conjs = [()] + [(m,) for m in range(16)]
    conjs += [(a,b) for a in range(16) for b in range(16) if a%8 != b%8]
    best = {}
    matches = 0
    for p in conjs:
        for i,w in enumerate(base):
            conj = p+w+tuple(undo(p))
            a = play(identity,conj)
            for j in bycent.get(a[36:], ()):
                raw = conj+base[j]
                b = play(identity,raw)
                if b[24:] != identity[24:]:
                    continue
                matches += 1
                v = tuple(simplify(raw))
                assert play(identity,v) == b
                if len(v)>23 or b[:24]==identity[:24]:
                    continue
                key=b[:24]
                old=best.get(key)
                if old is None or (len(v),v)<(len(old[0]),old[0]):
                    best[key]=(v,fmt(p),str(i),str(j))
    for k,(w,*_) in best.items():
        s=play(solved,w)
        assert s[24:]==solved[24:]
        check(s,undo(w))
    if args.compare:
        ext=json.loads(args.compare.read_text())
        other={bytes.fromhex(r['action']):word(r['word']) for r in ext['witnesses']}
        assert set(other)==set(best)
        assert all(len(w)==len(best[k][0]) and play(identity,w)==play(identity,best[k][0])
                   for k,w in other.items())
    union={}
    for line in args.single.read_text().splitlines():
        k,w,*_=line.split('\t')
        union[bytes.fromhex(k)]=word(w)
    initial=len(union)
    for k,(w,*_) in best.items():
        if k not in union or (len(w),w)<(len(union[k]),union[k]):
            union[k]=w
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/'pairs.tsv').write_text(''.join(
        f'{k.hex()}\t{fmt(w)}\t{p}\t{i}\t{j}\n' for k,(w,p,i,j) in sorted(best.items())))
    (args.output/'union.tsv').write_text(''.join(
        f'{k.hex()}\t{fmt(w)}\n' for k,w in sorted(union.items())))
    report=dict(conjugators=len(conjs),center_matches=matches,pair_actions=len(best),
        pair_costs=dict(sorted(Counter(len(w) for w,*_ in best.values()).items())),
        single_actions=initial,union_actions=len(union),additional=len(union)-initial,
        union_costs=dict(sorted(Counter(map(len,union.values())).items())),
        scope='Labelled body-fixed corner site actions, with actual reduced word costs. Positive witnesses only.')
    (args.output/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__':
    main()
