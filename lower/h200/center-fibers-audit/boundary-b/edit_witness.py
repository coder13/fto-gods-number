"""Test a finite edit neighborhood of a verified B solution against the six controls."""
from itertools import combinations,product
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import shared
from single_target import read_case,check_solution
from six_mixed_witnesses import rename_back
from model import frames,group_actions,step,play,undo

def main(source):
    receipt=json.loads(source.read_text());w=receipt['witness']
    p=HERE/'cases'/(receipt['target']+'.tsv')
    _,state,_,_=read_case(p)
    sol=[int(c,16) for c in w['solution']]
    frame=frames[w['frame']];word=undo(sol)
    assert play(frame,word)==state
    lookup={}
    for group in shared.GROUPS:
        for case in shared.cases(group):
            name,x,_,_=read_case(case)
            if name==receipt['target']:continue
            for p,c in group_actions():
                lookup.setdefault(step(c,step(x,p)),[]).append((case,p))
    found={};tested=0
    def test(v):
        nonlocal tested
        tested+=1
        x=play(frame,v)
        for case,p in lookup.get(x,()):
            if case.stem in found:continue
            ans=rename_back(p,undo(v))
            found[case.stem]=check_solution(case,ans,21)
    test(word)
    for i in range(21):
        for a in range(16):
            if a!=word[i]:test(word[:i]+[a]+word[i+1:])
    for i,j in combinations(range(21),2):
        for a,b in product(range(16),repeat=2):
            if a==word[i] or b==word[j]:continue
            v=word.copy();v[i]=a;v[j]=b;test(v)
    for i in range(21):
        v=word[:i]+word[i+1:]
        for j in range(21):
            for a in range(16):test(v[:j]+[a]+v[j:])
    return dict(source=receipt['target'],tested=tested,found=found,
        scope='At most two substitutions or one deletion and insertion in the witnessed scramble, with all paired symmetries. No exclusion.')
if __name__=='__main__':print(json.dumps(main(Path(sys.argv[1])),indent=2))
