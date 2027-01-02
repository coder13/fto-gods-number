"""Compare independently replayed unrestricted witnesses with five-run ledgers."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import gzip
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_route import A, End
from extend23 import check
from model import frames, play, solved, step


def main():
    fixture=json.loads((HERE/'pi-two-body-witnesses.json').read_text())
    manifest=json.loads((HERE/'four-run-body-panel-manifest.json').read_text())
    bodies={(r['slice'],r['sample']):bytes.fromhex(r['body']) for r in manifest['bodies']}
    corners=sorted(step(solved,p)[:24] for p in End(A).core)
    meta=json.loads((HERE.parent/'results/global-checker-five-run-join.json').read_text())
    ledgers={}
    for row in meta['bodies']:
        s=row['slice']
        with gzip.open(HERE.parent/f'results/global-checker-five-run-s{s}.tsv.gz','rb') as f:
            raw=f.read()
        assert sha256(raw).hexdigest()==row['ledger_sha256']
        ledgers[s]={}
        for line in raw.decode().splitlines():
            fields=line.split('\t')
            if fields[1]!='-':ledgers[s][int(fields[0])]=int(fields[1])
    rows=[]
    for r in fixture['targets']:
        state=bytes.fromhex(r['state'])
        assert state==corners[r['corner']]+bodies[r['slice'],r['sample']]
        word=[int(c,16) for c in r['word']]
        assert len(word)==r['cost']<=23 and play(state,word) in frames
        check(state,word,23)
        side=lambda m: 0 if m%8 in A else 1
        runs=1+sum(side(x)!=side(y) for x,y in zip(word,word[1:])) if word else 0
        five=ledgers[r['slice']].get(r['corner'])
        if runs<=5:assert five is not None and five<=len(word)
        rows.append(dict(id=r['id'],cost=len(word),witness_runs=runs,five_run_cost=five))
    print(json.dumps(dict(source_sha256=fixture['source_sha256'],
        witnesses=len(rows),outside_five_run_language=sum(r['five_run_cost'] is None for r in rows),
        witness_run_histogram=dict(sorted(Counter(r['witness_runs'] for r in rows).items())),
        rows=rows,scope='Conditional on the native five-run join completeness, missing entries '
        'need at least six runs within 23. This does not bound unrestricted distance below 24 '
        'or establish general coverage. All witness words are dual-replayed.'),indent=2))


if __name__=='__main__':
    main()
