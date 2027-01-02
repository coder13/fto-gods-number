"""Materialize one candidate from a frozen pooled-two-entry screen."""
import argparse,hashlib,json,sys
from pathlib import Path
from pooled_two_entry import load,ball,identity,moves,step,play,frames,ACTIONS,transform,check
from pooled_two_entry import replacement
from model import corner_tree

def sha(b):return hashlib.sha256(b).hexdigest()
def main(screen,index,out):
    d=json.loads(screen.read_text());r=d['reports'][index]
    sources=load(d['stage'])
    assert {k:v[2] for k,v in sources.items()}==d['source_hashes']
    target=bytes.fromhex(r['body']);corners=sorted(corner_tree())
    ci={c:i for i,c in enumerate(corners)};paths=ball(4);found={}
    for row,pair,act in r['sources']:
        body,words,_=sources[row];pair=tuple(pair);p,c=ACTIONS[act]
        inv=bytes(p.index(j) for j in identity)
        rename=tuple(moves.index(step(inv,step(m,p))) for m in moves)
        back=tuple(m^8 for m in reversed(pair))
        for corner,w in zip(corners,words,strict=True):
            sol=back+w if len(w)<=21 else replacement(paths,pair,w)
            if sol is None:continue
            s=transform(play(corner+body,pair),p,c)
            assert s[24:]==target
            i=ci[s[:24]]
            if i in found:continue
            v=tuple(rename[m] for m in sol)
            assert len(v)<=23 and play(s,v) in frames
            check(s,v);found[i]=v
    missing=sorted(set(range(11520))-found.keys())
    assert missing==r['missing_indices']
    out.mkdir(parents=True,exist_ok=False)
    (out/'screen.json').write_text(json.dumps(dict(best=[dict(body=r['body'],missing=len(missing))],
        source_families=d['stage'],source_screen_sha256=sha(screen.read_bytes()),candidate=index),indent=2)+'\n')
    (out/'best-words.tsv').write_text(''.join(f"{i}\t{''.join(format(m,'x') for m in w) or '-'}\n" for i,w in sorted(found.items())))
    (out/'best-missing.ids').write_text(''.join(f'{i}\n' for i in missing))
    print('materialized',len(found),'missing',len(missing))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('screen',type=Path);p.add_argument('index',type=int);p.add_argument('output',type=Path)
    a=p.parse_args();main(a.screen,a.index,a.output)
