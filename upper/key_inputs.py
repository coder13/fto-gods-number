"""Native 60-site input to key_search.cpp, independent of the GPU indices."""
from convert import initial, rows, frames
from ring_targets import RINGS, templates, normalize
from fibre_words import group
from join_data import B


def export():
    states=dict(templates())
    bases,_=normalize(states)
    with open('native-key.bin','wb') as out:
        out.write(initial)
        out.write(b''.join(rows[:16]+frames))
        out.write(bytes(RINGS)+bytes(B))
        for j,e in bases:
            out.write(states[j,e])
        count=0
        for h,t,c,m,r in group():
            p=bytes(h(bytes(range(24)))+t(bytes(range(24,60))))
            if {p[i] for i in B}!=set(B):
                continue
            assert bytes(initial[j] for j in p).translate(c)==frames[r[0]]
            for i,v in enumerate(m[:16]):
                assert bytes(p[q] for q in rows[v])==bytes(rows[i][q] for q in p)
            out.write(p+c[:60]+m[:16]+bytes([r[0]]))
            count+=1
        assert count==288


if __name__=='__main__':
    export()
