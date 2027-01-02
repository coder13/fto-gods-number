from pathlib import Path
from hashlib import sha256
w=Path(__file__).resolve().parent
def read(p):
    rows=p.read_text().splitlines()
    states={s for h,s in map(str.split,rows) if sha256(bytes.fromhex(s)).hexdigest()==h}
    assert len(states)==len(rows)
    return states
remaining=read(Path('results/global-reverse3/dense15/repair4/left78.tsv'))
active=read(w/'start.tsv')
assert active<=remaining and len(active)==24
for p in sorted(w.glob('r*.tsv')):
    missed=read(p.with_suffix('.left'))
    hits={s:t for s,t in map(str.split,p.read_text().splitlines())}
    assert active==missed|hits.keys() and not missed&hits.keys()
    logs=p.with_suffix('.log').read_text().splitlines()
    assert len(logs)==len(active)+2 and logs[-1].startswith('elapsed ')
    assert {h:int(n) for h,n,t in map(str.split,logs[1:-1])}=={sha256(bytes.fromhex(s)).hexdigest():len(hits.get(s,'')) for s in active}
    remaining-=hits.keys()
    active=missed
assert remaining=={s for p in (w/'proof').glob('left*.txt') for s in p.read_text().splitlines()}
(w/f'left{len(remaining)}.tsv').write_text(''.join(sha256(bytes.fromhex(s)).hexdigest()+'\t'+s+'\n' for s in sorted(remaining)))
print(len(remaining))
