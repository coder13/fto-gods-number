"""Try up to four substitutions with an exact last-change join."""
from pathlib import Path
import argparse,json,subprocess,sys,tempfile
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import shared
from single_target import read_case,check_solution
from six_mixed_witnesses import rename_back
from model import moves,frames,group_actions,step,play,undo

def main(source):
    j=json.loads(source.read_text());w=j['witness'];word=undo([int(c,16) for c in w['solution']])
    root=frames[w['frame']]
    assert len(word)==21 and play(root,word)==bytes.fromhex(w['state'])
    cases=[p for g in shared.GROUPS for p in shared.cases(g)]
    images=[]
    for i,p in enumerate(cases):
        name,x,_,_=read_case(p)
        if name==j['target'] or (HERE/('live-witness-'+name+'.json')).exists():continue
        for gi,(pos,col) in enumerate(group_actions()):
            images.append((i,gi,step(col,step(x,pos))))
    data='\n'.join(' '.join(map(str,x)) for x in [*moves,root,word,[len(images)]])
    data+='\n'+'\n'.join(f'{i} {g} '+' '.join(map(str,x)) for i,g,x in images)+'\n'
    with tempfile.TemporaryDirectory(prefix='fto-b-edit4-') as td:
        exe=Path(td)/'edit4'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'edit4.cpp'),'-o',str(exe)],check=True)
        r=subprocess.run([str(exe)],input=data,text=True,capture_output=True,timeout=180,check=True)
    found={}
    for line in r.stdout.splitlines():
        i,g,raw=line.split();i=int(i);g=int(g);v=[int(c,16) for c in raw]
        name,x,_,_=read_case(cases[i]);p,c=group_actions()[g]
        assert play(root,v)==step(c,step(x,p)) and sum(a!=b for a,b in zip(word,v))<=4
        found[name]=check_solution(cases[i],rename_back(p,undo(v)),21)
    return dict(source=j['target'],targets=len({i for i,_,_ in images}),found=found,
        scope='Up to four substitutions in the given 21-turn scramble, with paired symmetries. No exclusion.')
if __name__=='__main__':print(json.dumps(main(Path(sys.argv[1])),indent=2))
