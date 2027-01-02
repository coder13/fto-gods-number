"""Materialize both complete ledgers in the project format and check with Lean."""
from pathlib import Path
import sys,os,gzip,hashlib
r=Path(os.environ.get('FTO_DIR',str(Path(__file__).resolve().parents[3])))
sys.path.insert(0,str(r/'upper/construct23'))
from external_family import main
from model import corner_tree
home=Path(__file__).resolve().parent
for s in (list(map(int,sys.argv[1:])) or [6,23,4,20]):
    folder='tail' if s in (6,23) else 'replication'
    rows=[l.split() for l in gzip.open(home.parent/f'{folder}/final-{s}.tsv.gz','rt')]
    body=rows[0][1][48:]
    for j,(c,(i,x,w)) in enumerate(zip(sorted(corner_tree()),rows,strict=True)):
        assert j==int(i) and x==c.hex()+body and w!='-' and len(w)<=23
    data='FTO1 '+body+'\n'+''.join(line[2]+'\n' for line in rows)
    p=home/f'pilot-{s}.txt.gz'
    p.write_bytes(gzip.compress(data.encode(),mtime=0))
    main(p,f'Slice{s}Sample1',home/f'slice{s}')
