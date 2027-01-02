"""Bounded three-substitution search around one verified witness."""
from itertools import combinations
from operator import itemgetter
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import shared
from single_target import read_case,check_solution
from six_mixed_witnesses import rename_back
from model import frames,group_actions,step,play,undo,moves,identity

def main(source):
    j=json.loads(source.read_text());w=j['witness'];word=undo([int(c,16) for c in w['solution']])
    root=frames[w['frame']]
    assert play(root,word)==bytes.fromhex(w['state']) and len(word)==21
    lookup={}
    for g in shared.GROUPS:
        for p in shared.cases(g):
            name,x,_,_=read_case(p)
            if name==j['target']:continue
            for pos,col in group_actions():
                lookup.setdefault(step(col,step(x,pos)),[]).append((p,pos))
    get={}
    for a in range(22):
        for b in range(a,22):
            get[a,b]=itemgetter(*play(identity,word[a:b]))
    turns=[itemgetter(*m) for m in moves]
    # itemgetter returns a tuple for 60 indices.
    def apply(f,x):return bytes(f(x))
    prefixes=[play(root,word[:i]) for i in range(22)]
    found={};tested=0
    for i,jj,k in combinations(range(21),3):
        for a in range(16):
            if a==word[i]:continue
            x=apply(get[i+1,jj],apply(turns[a],prefixes[i]))
            for b in range(16):
                if b==word[jj]:continue
                y=apply(get[jj+1,k],apply(turns[b],x))
                for c in range(16):
                    if c==word[k]:continue
                    z=apply(get[k+1,21],apply(turns[c],y));tested+=1
                    for path,pos in lookup.get(z,()):
                        if path.stem in found:continue
                        v=word.copy();v[i],v[jj],v[k]=a,b,c
                        assert play(root,v)==z
                        found[path.stem]=check_solution(path,rename_back(pos,undo(v)),21)
    return dict(source=j['target'],tested=tested,found=found,
                scope='Exactly three substitutions in the verified 21-turn scramble, all paired symmetries.')
if __name__=='__main__':print(json.dumps(main(Path(sys.argv[1])),indent=2))
