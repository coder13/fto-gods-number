"""Rank 21-turn anchor opportunities by the new whole bodies within two moves."""
import argparse
import json
from pathlib import Path
from family_wave_reach import PRIOR, R
from model import corner_tree, group_actions, moves, solved, step, require
from neighbor_seeds import canonical


def ball(key):
    level={key}
    for _ in range(2):
        level|={canonical(step(solved[:24]+b,m[24:]))[0] for b in level for m in moves}
    return level


def baseline():
    complete={bytes.fromhex(l.split()[0]) for l in PRIOR.read_text().splitlines()}
    complete.update(bytes.fromhex(json.loads(l)['body'])
                    for p in (R/'reach-proofs.jsonl',R.parent/'global-splice-proofs.jsonl')
                    for l in p.read_text().splitlines())
    require(len(complete)==1752,'baseline')
    return complete


def candidates(w):
    complete=baseline()
    summaries={}
    for l in (w/'fixed.tsv').read_text().splitlines():
        k,layer,h,left,budget,*n=l.split()
        if int(budget)==22:
            require(int(left)==0 and int(n[0])>0, 'budget summary')
            summaries[k]=int(n[0])
    cs=sorted(corner_tree())
    result=[]
    for line in (w/'fixed-near.tsv').read_text().splitlines():
        key,h,*missing=line.split()
        b=bytes.fromhex(key)
        require(canonical(b)[0]==b and b in complete, 'expected completed anchor')
        stab=[(p,c) for p,c in group_actions() if step(c,step(solved[:24]+b,p[24:]))==b]
        require(len(stab)==int(h),'stabilizer')
        reached=set()
        for idx in missing:
            x=cs[int(idx)]
            orbit={step(c,step(x,p[:24])) for p,c in stab}
            require(x==min(orbit) and not orbit.intersection(reached),'overlapping representatives')
            reached.update(orbit)
        require(len(reached)==summaries.pop(key),'missing rows')
        added=ball(b)-complete
        result.append((len(missing), len(added), len(reached), key, list(map(int,missing))))
    require(not summaries,'omitted anchors')
    result.sort(key=lambda r:(-r[1]/r[0],r[0],r[3]))
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path,help='directory containing fixed.tsv and fixed-near.tsv')
    args=p.parse_args()
    print('representatives\tpotential_families\tmissing_corners\tanchor\tcorner_indices')
    for n,added,c,key,idx in candidates(args.folder):
        print(n,added,c,key,','.join(map(str,idx)),sep='\t')
