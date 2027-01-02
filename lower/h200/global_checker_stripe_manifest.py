"""Hash or verify the exact producer files used by the stripe audit."""
import argparse
import hashlib
import json
from pathlib import Path
from model import require

FILES=('report.json','bodies.bin.gz','verified.tsv.gz','bank0.mask.gz','bank1.mask.gz')

def inventory(root):
    out={}
    for i in range(48):
        for name in FILES:
            path=f'pair-{i:02d}/{name}'
            out[path]=hashlib.sha256((root/path).read_bytes()).hexdigest()
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--verify',type=Path)
    a=p.parse_args();actual=inventory(a.root)
    if a.verify:
        require(actual==json.loads(a.verify.read_text()),'producer file hashes')
        print('Verified',len(actual),'producer files')
    else:print(json.dumps(actual,indent=2,sort_keys=True))
