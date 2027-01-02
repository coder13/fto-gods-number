"""Regression on the known boundary1 meeting, duplicated across three targets."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import shared
source=shared.HERE.parent/'boundary1/case.tsv'
model=Path(sys.argv[2]).resolve()
shared.cases=lambda group:[source]*3
result=shared.run('03',Path(sys.argv[1]),model,57325,1,1,8,2,3,2,240)
assert result['verified']['status']=='witnesses'
assert len(result['verified']['hits'])==3
print(json.dumps(result['verified'],indent=2))
