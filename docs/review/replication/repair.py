"""Positive repair on outstanding pilot cases."""
import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/"family-here"))
from prepare import A,End,H,targets,step,solved,play
from model import frames
from extend23 import check
import sys,subprocess,select,time,gzip,json,hashlib
from pathlib import Path
root=H.parents[1]
sys.path.insert(0,str(root/'upper/construct23'))
from singletons import normalize,stickers
from convert import move
start=time.monotonic()
rows=[(s,i,bytes.fromhex(x)) for s,i,x in json.loads(Path('todo.json').read_text())]
cap=int(sys.argv[1]) if len(sys.argv)>1 else 2000
if len(sys.argv)>2:
    known={(r['name'],r['index']) for path in sys.argv[2:] for r in map(json.loads,open(path)) if r.get('word')}
    rows=[r for r in rows if r[:2] not in known]
p=subprocess.Popen([str(root/'upper/target/release/target-cpu'),str(root/'data/upper/local-tables'),'2',str(cap)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
def line(timeout):
    if not select.select([p.stdout],[],[],timeout)[0]:raise TimeoutError('solver')
    reply=p.stdout.readline()
    assert reply
    return reply.rstrip('\n')
count=0
try:
    assert line(60)=='ready'
    print('ready',len(rows),time.monotonic()-start,flush=True)
    with open('repair-'+str(cap)+'.jsonl','x',buffering=1) as out:
        for n,(name,ix,state) in enumerate(rows,1):
            raw,back=normalize(stickers(state))
            t=time.monotonic()
            p.stdin.write(raw+'\n');p.stdin.flush()
            echo,word=line(15+cap/1000).split('\t');assert echo==raw
            r=dict(name=name,index=ix,cap_ms=cap,seconds=time.monotonic()-t,state=state.hex(),status='unknown')
            if word:
                w=[move(back[m]) for m in word.split()]
                assert len(w)<=23 and play(state,w) in frames
                check(state,w,23);count+=1
                r.update(word=''.join(format(m,'x') for m in w),cost=len(w),status='verified')
            out.write(json.dumps(r)+'\n')
            if n%40==0:print(n,count,time.monotonic()-start,flush=True)
finally:
    p.stdin.close()
    try:p.wait(timeout=5)
    except subprocess.TimeoutExpired:p.terminate();p.wait(timeout=5)
print('done',len(rows),count,time.monotonic()-start,flush=True)
