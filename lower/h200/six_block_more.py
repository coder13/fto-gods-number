from order_six import targets,audit
from model import identity,solved,moves,allow,stabilizer,group_actions,step,undo
from inverse_six_test import conjugate
ids=[6207,6210,6321,6211,6319,6428,6431,6433,6437,6430,6434]
import subprocess, tempfile
from run import fmt,parse
from pathlib import Path
from functools import cache
target_queue=cache(targets)

def execute(src):
    root=Path(__file__).parent
    q=target_queue()
    rows=[identity,solved,*moves,allow]
    for p,c in stabilizer('-')[0]:
        rows.extend([p,conjugate(bytes(p.index(i) for i in identity))])
    goals={}
    for i in ids:
        for g,(p,c) in enumerate(group_actions()):goals[step(c,step(q[i],p))]=(i,g)
    if 'rotate' in src:
        p,c=next((p,c) for p,c in stabilizer('-')[0] if conjugate(p)[:8]==(5,0,2,3,6,1,7,4))
        ren=[conjugate(a) for a,b in stabilizer('-')[0] if {conjugate(a)[j]%8 for j in (2,3)}=={2,3}]
        rows=[identity,solved,*moves,allow,p,c,[len(ren)],*ren]
        goals={x:v for x,v in goals.items() if step(c,step(x,p))==x}
    rows.append([len(goals)])
    rows.extend([i,g,*x] for x,(i,g) in goals.items())
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'probe'
        subprocess.run(['c++','-O3','-std=c++17',root/src,'-o',exe],check=True)
        ans=subprocess.check_output([exe],input='\n'.join(' '.join(map(str,r)) for r in rows)+'\n',text=True)
    hits={}
    for r in ans.splitlines():
        i,g,s=r.split();i=int(i)
        p=group_actions()[int(g)][0]
        rename=conjugate(bytes(p.index(j) for j in identity))
        w=undo([rename[m] for m in parse(s)])
        hits.update(audit(q,[f'{i}\t{q[i].hex()}\t{fmt(w)}']))
    print(hits)
    if hits:
        from six_pair_search import save
        save(q,hits,root/(src+'.tsv.gz'))
if __name__=='__main__':
    execute('six_block_more.cpp')
    execute('six_block_more_rotate.cpp')
