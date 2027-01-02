"""Produce binary tables for the cost-oriented six-run pilot."""
import sys,json,pathlib,os,struct,time
H=pathlib.Path(os.getenv("FTO_H200",str(pathlib.Path(__file__).resolve().parents[3]/'lower/h200')))
sys.path.insert(0,str(H))
from global_checker_six_run_preflight import triple_index
from global_checker_five_run_join import Transport
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from model import moves,rotations,solved,step,play,undo
def pack(x): return sum(v<<(2*i) for i,v in enumerate(x))
def edge_matches(target,first,second,budget):
    _,_,prefixes=first
    suffix,_,_=second
    for rr,rot in enumerate(rotations):
        y=step(target,inv(rot))
        edge=bytes(v-24 for v in y[24:36])
        for pi,cost,abc in prefixes:
            if cost>budget:continue
            for d,def_ in suffix.get(mul(pi,edge),()):
                if cost+d<=budget:yield rr,abc+def_
def targets():
    ds=json.loads((H/'results/global-checker-five-run-join.json').read_text())['bodies']
    for row in ds: yield str(row['slice']),bytes(24)+bytes.fromhex(row['body']),23
    for f,w in ((3,[0,3,1,4]),(7,[3,0,4])):
        yield 'c'+str(f),step(play(solved,w),rotations[f]),len(w)
def pal(x,side):
    cols=sorted({solved[h] for h in S[side]})
    return bytes(cols.index(x[h]) for h in S[side])
if __name__=='__main__':
    start=time.monotonic()
    a,b=End(A),End(B)
    with open('tables.bin','wb') as out:
        for side,(end,opp) in enumerate(((a,b),(b,a))):
            tr=Transport(end,S[side])
            out.write(end.depth)
            out.write(b''.join(tr.core))
            out.write(b''.join(proj(p,S[side]) for p in opp.trit))
            out.write(pal(solved,side))
            out.write(struct.pack('<I',len(tr.stab)))
            for group in tr.stab:
                out.write(struct.pack('<I',len(group)))
                out.write(b''.join(group))
            for x,(o,t) in tr.which.items():
                out.write(struct.pack('<IHH',pack(x),o,tr.index[t]))
            print('palette',side,len(tr.stab),time.monotonic()-start,flush=True)
            del tr
    idx=[triple_index(a,b),triple_index(b,a)]
    pre=json.loads((H/'results/global-checker-six-run-preflight.json').read_text())['bodies']
    for case,(name,target,budget) in enumerate(targets()):
        with open(name+'.bin','wb') as out:
            out.write(bytes([budget]))
            for rr,rot in enumerate(rotations):
                y=step(target,inv(rot))
                for side in range(2): out.write(pal(y,side))
            for side,(l,r) in enumerate((idx,idx[::-1])):
                rows=list(edge_matches(target,l,r,budget))
                print('case',name,side,len(rows),time.monotonic()-start,flush=True)
                if case<2:assert len(rows)==pre[case]['orders'][side]['price_lower_pass23']
                out.write(struct.pack('<I',len(rows)))
                for f,t in rows:out.write(bytes([f,*t]))
