"""Emit exact fixed-coordinate complement of the frozen forward and reciprocal panels."""
from global_checker_panel_gaps import keys,seen,corners,folder,gzip,Counter,require
from extend23 import check
from pathlib import Path
import sys
for n,total in ((6,75006),(7,82980)):
    with gzip.open(folder/f'reciprocal{n}.tsv.gz','rt') as f:
        for l in f:
            raw,path=l.split()
            x=bytes.fromhex(raw)
            require(x[:24] in corners and x[:24] not in seen[x[24:]],'duplicate or illegal')
            check(x,[int(m,16) for m in path])
            seen[x[24:]].add(x[:24])
    require(sum(map(len,seen.values()))==total,'total')
gaps=[corners-seen[k] for k in keys]
print('remaining',list(map(len,gaps)),Counter(sum(c in g for g in gaps) for c in corners))
Path(sys.argv[1]).write_text(''.join((c+k).hex()+'\n' for k,g in zip(keys,gaps) for c in sorted(g)))
