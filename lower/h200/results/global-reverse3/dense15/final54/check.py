from pathlib import Path
from hashlib import sha256
w=Path(__file__).resolve().parent
def read(p):
    rows=p.read_text().splitlines()
    states={s for h,s in map(str.split,rows) if sha256(bytes.fromhex(s)).hexdigest()==h}
    assert len(states)==len(rows)
    return states
remaining=read(Path('results/global-reverse3/dense15/repair8/left54.tsv'))
active=read(w/'start.tsv')
assert active==remaining and len(active)==54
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
assert not remaining
import gzip
sources=[]
names=[]
for i in range(1,9):
    header,rest=(w/'proof'/f'Body{i}.lean').read_text().split('\n',1)
    assert header=='import Fto.Lower.GlobalFamily'
    with gzip.open(w/'proof'/f'body{i}.txt.gz','rt') as f:
        name='Examples.Gap'+f.readline().split()[1]
        assert len(list(f))==11520
    assert rest.startswith('namespace Fto.'+name+'\n')
    sources.append(rest)
    names.append(name)
assert len(set(names))==8
cases=' ∨\n      '.join('Fibre.sameBase s '+n+'.base' for n in names)
proof='\n'.join('  · exact '+n+'.covered hs h' for n in names)
out='import Fto.Lower.GlobalFamily\n'+'\n'.join(sources)+f'''
namespace Fto.PanelEight
theorem covered {{s : State}} (hs : legal s)
    (hb : {cases}) : within s 23 := by
  rcases hb with h | h | h | h | h | h | h | h
{proof}
#print axioms covered
end Fto.PanelEight
'''
(w/'proof'/'PanelEight.lean').write_text(out)
