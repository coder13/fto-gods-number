"""Export the pinned repository's move, group and selected slice data to plain integers."""
import hashlib,json,pathlib,sys
p=pathlib.Path(sys.argv[1])/'lower/h200'
sys.path.insert(0,str(p))
from model import frames,moves,step,group_actions
from global_checker_guard_slice_seeds import S
from global_checker_route import A,B
manifest=p/'results/global-checker-guard-selected-slices.json'
assert hashlib.sha256(manifest.read_bytes()).hexdigest()=='2d5b65991afa493ae649a6c415125f12c57c249ff163b02851ef6a5a36bed0dd'
for row in (*moves,*frames,A,B,S[0]): print(*row)
for sites,colors in group_actions(): print(*sites,*colors)
for row in json.loads(manifest.read_text())['rows']:
    assert row['side']==0
    for o in row['color_orbits']: print(*bytes.fromhex(o['representative']))
