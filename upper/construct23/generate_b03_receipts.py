import re,itertools,json,os
from pathlib import Path
repo=Path(__file__).resolve().parents[2]
audit=Path(os.environ.get('FTO_B03_AUDIT',str((Path(__file__).resolve().parents[2] / 'docs/review'))))
rows=[list(map(int,x.split())) for x in (audit/'upper-here/model.txt').read_text().splitlines()]
moves=[bytes(x) for x in rows[:16]]
slots=rows[30]; palettes=[bytes(x) for x in rows[607:631]]
src=(repo/'lean/Fto/Symmetry.lean').read_text()
def table(n):
 t=src.split('def '+n+' : Array Row := #[')[1].split('\n]')[0]
 return [(int(x,16).to_bytes(60,'little'),int(y,16).to_bytes(60,'little')) for x,y in re.findall(r'⟨(0x[0-9a-f]+),\s*(0x[0-9a-f]+)',t)]
R,C=table('rotations'),table('relabelings')
G=[(bytes(c[r[i]] for i in range(60)),cc) for r,_ in R for c,cc in C]
def act(s,g):
 p,c=g; return bytes(c[s[p[i]]] for i in range(60))
def run(s,w):
 for m in w:s=bytes(s[i] for i in moves[m])
 return s
forced=json.loads((audit/'followup/B03-forced.json').read_text())[0]
y=bytes.fromhex(forced['destination']);p=bytes.fromhex(forced['site']);c=bytes.fromhex(forced['color'])
# Invert the named (3,13) physical map to recover b03.
b=bytearray(60);invcol=bytes(c.index(i) for i in range(60))
for i in range(60):b[p[i]]=invcol[y[i]]
b=bytes(b)
bad={act(b,g) for g in G}
assert len(bad)==576 and y in bad
byp=[bytes.fromhex(x['start']) for name in ['B03-six.json','B03-extra.json'] for x in json.loads((audit/'followup'/name).read_text())]
lookup={}
for ai,(p,c) in enumerate(G):
 invc=bytes(c.index(i) for i in range(60))
 indices=[p[i] for i in slots]
 for j,pal in enumerate(palettes):
  pairs=sorted((i,invc[v]) for i,v in zip(indices,pal))
  ix=tuple(i for i,_ in pairs); val=bytes(v for _,v in pairs)
  lookup.setdefault(ix,{}).setdefault(val,(ai,j))
# Only the two possible side site sets occur.
assert len(lookup)==2
words=[()]+[(i,) for i in range(16)]+list(itertools.product(range(16),repeat=2))
def safe(s):
 for w in words:
  t=run(s,w)
  for ix,vals in lookup.items():
   hit=vals.get(bytes(t[i] for i in ix))
   if hit:
    ai,j=hit; u=act(t,G[ai])
    if u not in bad:return w,ai,j,u
 return None
out=[]
for v in words:
 s=run(y,v)
 if s in byp:out.append({'v':v,'bypass':byp.index(s)});continue
 h=safe(s)
 assert h is not None,(v,s.hex())
 w,ai,j,u=h
 out.append({'v':v,'w':w,'a':ai,'j':j,'endpoint':u.hex()})
# Receipts are deterministic physical paths, not shortest paths.
print(json.dumps(out, separators=(',', ':')))
