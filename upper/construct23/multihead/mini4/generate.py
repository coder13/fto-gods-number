from pathlib import Path
import json
p=Path(__file__).resolve().parent
shift=dict(zip('3476bcfe',range(8)))
def seq(s,table):return '['+','.join(str(table[c]) for c in s)+']'
move={c:int(c,16) for c in '0123456789abcdef'}
records=json.loads((p/'rules.json').read_text()); assert len(records)==129
rules=',\n  '.join('⟨'+','.join([seq(u,move),seq(v,move),str(b),str(a),str(c),str(d),str(e)])+'⟩' for u,v,b,a,c,d,e in records)
bridges=[seq(w,shift) for w in (p/'bridge-words.txt').read_text().splitlines()]
assert len(bridges)==4
idx=[23,4,3,9,10,17,15,12,31,29,24,20,18,26,28,19,1,2,11,22,6,21,14,13,16,5,7,8,27,25,0,30]
src=[l.split()[1] for l in (p.parent/'shell.tsv').read_text().splitlines() if l.startswith('12918435 ')]
repair=[]
for i in range(4):
 rows=[l.split() for l in (p/f'repairs-{i}.tsv').read_text().splitlines()];assert [r[0] for r in rows]==src
 z={j:seq(w,shift) for j,(_,w) in zip(idx,rows)};assert len(z)==32
 repair.append('['+',\n    '.join(z[j] for j in range(32))+']')
header=(p/'header.txt').read_text()
header=header.replace('/* RULES */',rules).replace('/* BRIDGES */',',\n  '.join(bridges)).replace('/* REPAIRS */',',\n  '.join(repair))
(p.parent.parent/'MiniLibrary.lean').write_text(header)
