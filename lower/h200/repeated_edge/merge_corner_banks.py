"""Merge short body-preserving corner certificates at the solved body."""
import argparse,hashlib,json,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from model import play,solved,undo
from extend23 import check

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('collision',type=Path);p.add_argument('actions',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--max-length',type=int,choices=range(1,24),default=18)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    start=time.perf_counter();bank={};counts={}
    for label,words in [('collision',a.collision.read_text().splitlines()),
                        ('actions',[l.split('\t')[2] for l in a.actions.read_text().splitlines()])]:
        accepted=0
        for raw in words:
            w=tuple(int(c,16) for c in raw)
            if len(w)>a.max_length:continue
            s=play(solved,w)
            if s[24:]!=solved[24:]:continue
            accepted+=1
            k=s[:24]
            if k not in bank or (len(w),w)<(len(bank[k]),bank[k]):bank[k]=w
        counts[label]=accepted
    for k,w in bank.items():
        s=play(solved,w)
        if s[:24]!=k or check(s,undo(w),a.max_length)!=solved:raise ValueError('dual replay')
    raw=''.join(''.join(f'{m:x}' for m in w)+'\n' for _,w in sorted(bank.items())).encode()
    # An empty line represents the identity.
    with a.output.open('xb') as f:f.write(raw)
    print(json.dumps(dict(input_rows=counts,distinct=len(bank),sha256=hashlib.sha256(raw).hexdigest(),
                          seconds=time.perf_counter()-start)))
if __name__=='__main__':main()
