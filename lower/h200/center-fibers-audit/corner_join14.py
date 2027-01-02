"""Find and replay visible corner-only loops with a bounded 6+6 join."""
from array import array
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from family_wave_mixed_incidence_verify import AS, BS
from model import allow, corner_tree, identity, moves, play, solved, undo


def word(n, d):
    return [(n >> (4*i)) & 15 for i in range(d)]


def main():
    start = time.perf_counter()
    corners = sorted(corner_tree())
    ci = {c:i for i,c in enumerate(corners)}
    cm = array('H', (ci[bytes(c[m[i]] for i in range(24))] for c in corners for m in moves))
    parts = (tuple(range(24,36)), tuple(AS), tuple(BS))
    assert all({m[i] for i in p} == set(p) for m in moves for p in parts)
    maps = [bytes(p.index(m[i]) for m in moves for i in p) for p in parts]
    codes = []
    for p in (AS, BS):
        colours = sorted({solved[i] for i in p})
        assert len(colours) == 4
        codes.append(sum(colours.index(solved[i]) << (2*j) for j,i in enumerate(p)))
    with tempfile.TemporaryDirectory(prefix='fto-corner-join-') as tmp:
        d = Path(tmp)
        exe, data = d/'join', d/'input'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_name('corner_join14.cpp')),'-o',str(exe)],check=True)
        with data.open('wb') as f:
            cm.tofile(f)
            for m in maps: f.write(m)
            f.write(allow)
            f.write(ci[solved[:24]].to_bytes(4,'little'))
            for c in codes: f.write(c.to_bytes(8,'little'))
        with data.open('rb') as f:
            result = json.loads(subprocess.check_output([exe],stdin=f,text=True))
    rows = result.pop('rows')
    cert = []
    for c,u,du,v,dv,m,n in rows:
        w = word(u,du) + [m,n] + undo(word(v,dv))
        x = play(solved,w)
        assert x[:24] == corners[c] and x[24:] == solved[24:]
        cert.append(dict(corner=c, word=''.join(format(m,'x') for m in w)))
    hist = Counter(len(r['word']) for r in cert)
    result.update(corner_actions=len(cert), cost_histogram=dict(sorted(hist.items())),
                  seconds=round(time.perf_counter()-start,3),
                  scope='Visible corner actions from two trace-normal halves of length at most 6 and two middle turns, fixing visible edges and centres.')
    print(json.dumps(result,indent=2))
    if len(sys.argv)>1:
        out = Path(sys.argv[1])
        assert not out.exists()
        out.write_text(json.dumps(cert,separators=(',',':'))+'\n')


if __name__ == '__main__':
    main()
