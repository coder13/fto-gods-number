from pathlib import Path
d=Path(__file__).resolve().parent
idx=[23,4,3,9,10,17,15,12,31,29,24,20,18,26,28,19,1,2,11,22,6,21,14,13,16,5,7,8,27,25,0,30]
shift=dict(zip('3476bcfe',range(8)))
rows=[s.split() for s in (d/'partition-repairs.tsv').read_text().splitlines()]
src=[s.split() for s in (d/'shell.tsv').read_text().splitlines() if s.startswith('12918435 ')]
assert len(rows)==len(src)==32 and [r[0] for r in rows]==[r[1] for r in src]
zs={i:'['+','.join(str(shift[c]) for c in w)+']' for i,(_,w) in zip(idx,rows)}
assert sorted(zs)==list(range(32))
values=',\n  '.join(zs[i] for i in range(32))
header=(d/'partition-rule-header.txt').read_text()
(d.parent/'PartitionRuleExample.lean').write_text(header.replace('/* TABLE */',values))
