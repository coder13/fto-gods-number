from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'tail'))
from setup import *
def panel():
    data=json.loads((H/'center-fibers-audit/four-run-body-panel-manifest.json').read_text())
    assert [(r['slice'],r['sample']) for r in data['bodies']]==[(i,j) for i in range(24) for j in (0,1)]
    for r in data['bodies']:yield f"{r['slice']}/{r['sample']}",bytes(24)+bytes.fromhex(r['body']),23,(),2
if __name__=='__main__':emit(list(panel()))
