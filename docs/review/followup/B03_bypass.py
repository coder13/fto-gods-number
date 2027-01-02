"""Direct 23-turn fallback checks only for the five fixed-side predecessors."""
from pathlib import Path
import sys,json,subprocess,select
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'family-here'))
from prepare import H,play,moves,step
from model import frames
from extend23 import check
root=H.parents[1]
sys.path.insert(0,str(root/'upper/construct23'))
from singletons import normalize,stickers
from convert import move
out=here/'B03-bypass.json'
spec,=json.loads((here/'B03-forced.json').read_text())
def binary(word):return [int(j,16) for j in word]
def encode(w):return ''.join(format(i,'x') for i in w)
def verify(rows):
 for r,case in zip(rows,spec['forced']):
    state=bytes.fromhex(case['start'])
    assert r['start']==case['start']
    assert play(state,binary(case['only_action']))==bytes.fromhex(spec['destination'])
    if r['word']:
        w=binary(r['word'])
        assert len(w)<=23 and play(state,w) in frames
        check(state,w,23)
        assert play(state,w[:2])!=bytes.fromhex(spec['destination'])
    print(case['only_action'],len(r['word']) or 'unknown',r['word'])
 assert len(rows)==len(spec['forced'])==5
if out.exists():
 verify(json.loads(out.read_text()));sys.exit()
p=subprocess.Popen([str(root/'upper/target/release/target-cpu'),str(root/'data/upper/local-tables'),'1','3500'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
def line():
    assert select.select([p.stdout],[],[],20)[0]
    r=p.stdout.readline()
    assert r
    return r.rstrip('\n')
rows=[]
try:
 assert line()=='ready'
 for case in spec['forced']:
    state=bytes.fromhex(case['start'])
    raw,back=normalize(stickers(state))
    p.stdin.write(raw+'\n');p.stdin.flush()
    echo,word=line().split('\t');assert echo==raw
    w=[move(back[m]) for m in word.split()]
    rows.append(dict(start=state.hex(),word=encode(w)))
finally:
 p.stdin.close();p.wait(timeout=10)
verify(rows)
out.write_text(json.dumps(rows,indent=2)+'\n')
