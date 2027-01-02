"""Add a forced terminal run of one move. The preceding six end on the opposite side."""
from prepare import *
if __name__=='__main__':
    start=time.monotonic()
    a,b=End(A),End(B)
    idx=[triple_index(a,b),triple_index(b,a)]
    for name,target,budget in list(targets())[:2]:
        for move in range(16):
            parent=step(target,moves[move^8])
            with open(name+'x'+str(move)+'.bin','wb') as out:
                out.write(bytes([budget-1]))
                for rr,rot in enumerate(rotations):
                    y=step(parent,inv(rot))
                    for side in range(2): out.write(pal(y,side))
                for side,(l,r) in enumerate((idx,idx[::-1])):
                    rows=list(edge_matches(parent,l,r,budget-1)) if move%8 in (A,B)[side] else []
                    out.write(struct.pack('<I',len(rows)))
                    for f,t in rows:out.write(bytes([f,*t]))
            print(name,move,time.monotonic()-start,flush=True)
