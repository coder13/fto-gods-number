"""Close a verified body-preserving corner bank under pairs costing at most 23."""
import argparse,collections,hashlib,json,operator,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from model import identity,play,solved,undo
from extend23 import check

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path);p.add_argument('output',type=Path);p.add_argument('report',type=Path)
    a=p.parse_args()
    if a.output.exists() or a.report.exists():p.error('fresh outputs required')
    start=time.perf_counter();bank={}
    def put(c,w):
        old=bank.get(c)
        if old is None or (len(w),w)<(len(old),old):bank[c]=w
    for line in a.input.read_text().splitlines():
        w=tuple(int(c,16) for c in line);x=play(solved,w)
        if x[24:]!=solved[24:] or len(w)>23:raise ValueError('invalid input')
        put(x[:24],w)
    original=dict(bank)
    # Each generator is a physical site permutation, so applying it to the
    # current colours is exact even when several physical permutations share
    # a coloured endpoint. Retaining the cheapest witness is sufficient.
    gens=[(len(w),w,operator.itemgetter(*play(identity,w)[:24]))
          for w in original.values() if w]
    gens.sort(key=lambda x:(x[0],x[1]))
    tests=0
    for c,w in original.items():
        if not w:continue
        for n,v,apply in gens:
            if len(w)+n>23:break
            d=bytes(apply(c));tests+=1
            put(d,w+v)
    composed=time.perf_counter()
    for c,w in bank.items():
        x=c+solved[24:]
        if play(solved,w)!=x:raise ValueError('composite replay')
        check(x,undo(w))
    raw=''.join(''.join(f'{m:x}' for m in w)+'\n' for c,w in sorted(bank.items())).encode()
    a.output.write_bytes(raw)
    r=dict(scope='One or two supplied body-preserving scrambles, total ≤23; no shortest-distance claim.',
           input_sha256=hashlib.sha256(a.input.read_bytes()).hexdigest(),input_actions=len(original),
           actions=len(bank),pair_tests=tests,new_actions=len(bank.keys()-original.keys()),
           length_histogram=dict(sorted(collections.Counter(map(len,bank.values())).items())),
           output_sha256=hashlib.sha256(raw).hexdigest(),
           seconds=dict(compose=composed-start,verify=time.perf_counter()-composed,total=time.perf_counter()-start))
    a.report.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__':main()
