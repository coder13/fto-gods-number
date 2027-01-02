"""Use the review's six-run solver on the unresolved predecessor states, once per body."""
from pathlib import Path
import sys,tempfile,subprocess,json,os
here=Path(__file__).resolve().parent
tail=here.parent/'tail'
sys.path.insert(0,str(tail))
from setup import emit,End,A,B,step,play,undo,rotations,solved
from extend23 import rename,check
from audit_rows import native_end
spec,=json.loads((here/'B03-forced.json').read_text())
cases=json.loads((here/'B03-bypass.json').read_text())
out=here/'B03-six.json'
phase=int(sys.argv[1]) if len(sys.argv)>1 else 0
if phase:
 cases=json.loads(out.read_text())
 out=here/'B03-seven.json'
if not out.exists():
 jobs=[]
 for r in cases:
    if r['word']:continue
    x=bytes.fromhex(r['start'])
    if not phase:jobs.append((r['start'],x,23,(),2))
    else:
        for j in range(16):jobs.append((r['start'],x,23,(j,),int(j%8 in B)))
 assert jobs
 ends=End(A),End(B)
 with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    Path('tables.bin').symlink_to(tail/'tables.bin')
    emit(jobs)
    subprocess.run([str(tail/'edges')],check=True,timeout=15)
    subprocess.run([str(tail/'join'),*map(str,range(len(jobs)))],check=True,timeout=90)
    for k,(name,x,cap,extra,_) in enumerate(jobs):
        r=next(r for r in cases if r['start']==name)
        if r['word']:continue
        goal=play(x,undo(extra))
        for line in open(str(k)+'.tsv'):
            side,f,d0,*t=map(int,line.split())
            seq=sum((ends[(side+j)%2].path(81*c+a) for j,(a,c) in enumerate(zip(t[:6],t[6:]))),[])
            y=step(native_end(solved,seq),rotations[f])
            if y!=goal:continue
            w=list(undo(extra))+rename(rotations[f],undo(seq))
            check(x,w,cap)
            r['word']=''.join(format(i,'x') for i in w)
            break
    os.chdir(here)
 out.write_text(json.dumps(cases,indent=2)+'\n')
for case,r in zip(spec['forced'],json.loads(out.read_text())):
 assert r['start']==case['start']
 w=[int(i,16) for i in r['word']]
 if w:
    check(bytes.fromhex(r['start']),w,23)
    assert play(bytes.fromhex(r['start']),w[:2])!=bytes.fromhex(spec['destination'])
 print(case['only_action'],len(w) or 'unknown',r['word'])
