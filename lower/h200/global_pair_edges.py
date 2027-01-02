"""Enumerate exact edge stabilizers and transporters to the inverse edge representative."""
from collections import defaultdict
from operator import itemgetter
from pathlib import Path
import io
import subprocess
from tempfile import TemporaryDirectory
from pair_minimum import write_actions
from model import group_actions, require
from six_inverse_count import inverse

HERE=Path(__file__).resolve().parent


def records():
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'edges'
        subprocess.run(['c++','-O3','-std=c++17',HERE/'pair_minimum.cpp','-o',exe],check=True)
        data=io.StringIO()
        write_actions(data)
        lines=subprocess.check_output([exe,'--edge-census'],input=data.getvalue(),text=True)
    groups=defaultdict(dict)
    for i,(p,c) in enumerate(group_actions()):
        sites=bytes(j-24 for j in p[24:36])
        color=bytes(j-24 for j in c[24:36])
        groups[sites][color.index(0)]=(color.ljust(256,b'\0'),i)
    require(len(groups)==48 and all(len(v)==12 for v in groups.values()),'edge normalizers')
    maps=[(s[0],itemgetter(*s),[g[j] for j in range(12)]) for s,g in groups.items()]
    for line in lines.splitlines():
        raw,h=line.split()
        e=bytes(int(d,16) for d in raw)
        t=inverse(e)
        stab=[]
        opp=None
        for first,get,pick in maps:
            tr,g=pick[e[first]]
            x=bytes(get(e)).translate(tr)
            if x==e:stab.append(g)
            elif x<e:raise ValueError('noncanonical edge')
            tr,g=pick[t[first]]
            y=bytes(get(t)).translate(tr)
            if opp is None or y<opp:
                opp,by=y,g
        require(len(stab)==int(h) and 0 in stab,'wrong stabilizer')
        yield e,opp,tuple(sorted(stab)),by


if __name__=='__main__':
    for e,t,H,by in records():
        print(e.hex(),t.hex(),by,*H)
