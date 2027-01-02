"""Cost of an exhaustive bidirectional scramble scan, before early exits or prior hits."""
from collections import Counter, defaultdict
import io
import json
from operator import itemgetter
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from body_census import fixed_centres
from model import group_actions, require
from pair_minimum import write_actions
from palette_census import pattern_count
from six_inverse_count import actions, inverse, roots, compose, parity

HERE=Path(__file__).resolve().parent


def census():
    require(__debug__,'checks must be enabled')
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'edges'
        subprocess.run(['c++','-O3','-std=c++17',HERE/'pair_minimum.cpp','-o',exe],check=True)
        data=io.StringIO()
        write_actions(data)
        lines=subprocess.check_output([exe,'--edge-census'],input=data.getvalue(),text=True)
    groups=defaultdict(dict)
    for p,c in group_actions():
        sites=bytes(j-24 for j in p[24:36])
        colour=bytes(j-24 for j in c[24:36])
        groups[sites][colour.index(0)]=(colour.ljust(256,b'\0'),fixed_centres(p,c),pattern_count(p))
    require(len(groups)==48 and all(len(v)==12 for v in groups.values()),'normalization')
    actions48=[(s[0],itemgetter(*s),[lookup[i] for i in range(12)]) for s,lookup in groups.items()]
    edges={}
    for line in lines.splitlines():
        text,h=line.split()
        e=bytes(int(d,16) for d in text)
        t=inverse(e)
        opposite=t
        k=batches=bodies=0
        for first,get,pick in actions48:
            tr,n,m=pick[e[first]]
            x=bytes(get(e)).translate(tr)
            if x==e:
                k+=1
                bodies+=n
                batches+=m
            elif x<e:
                raise ValueError('edge representative')
            y=bytes(get(t)).translate(pick[t[first]][0])
            if y<opposite:opposite=y
        require(k==int(h) and bodies%k==batches%k==0 and e not in edges,'edge mass')
        edges[e]=(opposite,bodies//k,batches//k,k)
    require(len(edges)==416888,'edge census')
    summary=Counter()
    for e,(t,n,m,k) in edges.items():
        back,other_n,other_m,h=edges[t]
        require(back==e and h==k,'opposite pairing')
        summary['all_bodies']+=n
        summary['all_palette_batches']+=m
        if t==e:
            summary['self_edges']+=1
            summary['self_bodies']+=n
            summary['self_palette_batches']+=m
        if (n,m,e)<=(other_n,other_m,t):
            summary['scan_edges']+=1
            summary['scan_bodies']+=n
            summary['scan_palette_batches']+=m
            if k==1:summary['scan_free_bodies']+=n
        else:
            summary['paired_edges_skipped']+=1
            summary['paired_bodies_skipped']+=n
            summary['paired_palette_batches_skipped']+=m
    reference=json.loads((HERE/'results/palette-census.json').read_text())
    require(summary['all_bodies']==reference['standard_body_classes'] and
            summary['all_palette_batches']==reference['palette_batches'],'Burnside cross-check')
    twisted=sum(roots(compose(a,inverse(b)),parity(b)) for a,b in actions())
    require(summary['self_edges']*576==twisted,'twisted edge Burnside')
    return dict(sorted(summary.items()))


if __name__=='__main__':print(json.dumps(census(),indent=2))
