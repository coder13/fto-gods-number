"""Run the single predeclared row-204 transfer. No new direct search."""
import argparse,gzip,hashlib,json,subprocess,sys,tempfile,time
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves,identity,step,play,frames,corner_tree
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check
from neighbor_transfer import ball,body_image,simplify_any

def sha(b):return hashlib.sha256(b).hexdigest()
def main(out):
    plan=json.loads((HERE/'heldout-plan.json').read_text())
    parent=plan['parent'];row=parent['row']
    assert row==204
    out.mkdir(parents=True,exist_ok=False)
    times={};start=time.monotonic();tick=start
    bundle=HERE.parent/'families/bundle'
    ledger=gzip.decompress((bundle/f'{row}.txt.gz').read_bytes())
    lean=gzip.decompress((bundle/f'Family{row}.lean.gz').read_bytes())
    assert sha(ledger)==parent['ledger_sha256'] and sha(lean)==parent['lean_sha256']
    lines=ledger.decode().splitlines()
    tag,raw=lines[0].split();body=bytes.fromhex(raw)
    assert tag=='FTO1' and raw==parent['body'] and len(lines)==11521
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    words=[tuple(int(c,16) for c in w) if w!='-' else () for w in lines[1:]]
    for corner,w in zip(corners,words,strict=True):
        s=corner+body
        assert len(w)<=23 and play(s,w) in frames
        check(s,w)
    times['source_decode_native_geometric']=round(time.monotonic()-tick,3)
    tick=time.monotonic()
    with tempfile.TemporaryDirectory(prefix='fto-heldout-') as tmp:
        src=Path(tmp)/f'Family{row}.lean';src.write_bytes(lean)
        p=subprocess.run(['lake','env','lean','-j1',str(src)],cwd=ROOT/'lean',
                         capture_output=True,text=True)
        assert p.returncode==0,(p.stdout,p.stderr)
        assert 'Construct23Family204.family' in p.stdout and '[propext, Classical.choice, Quot.sound]' in p.stdout
        (out/'source-lean.log').write_text(p.stdout+p.stderr)
    times['source_lean_replay']=round(time.monotonic()-tick,3)
    tick=time.monotonic()
    target=bytes.fromhex(plan['target_body'])
    assert play(bytes(24)+body,(plan['target_move'],))[24:]==target
    maps=[]
    for m in range(16):
        b=play(bytes(24)+body,(m,))[24:]
        for a,(p,c) in enumerate(ACTIONS):
            if body_image(b,p,c)!=target:continue
            inv=bytes(p.index(j) for j in identity)
            rename=tuple(moves.index(step(inv,step(q,p))) for q in moves)
            maps.append((m,a,p,c,rename))
    assert maps
    paths=ball(5);found={};offers=0
    for i,(corner,w) in enumerate(zip(corners,words,strict=True)):
        s=corner+body
        for m,a,p,c,rename in maps:
            v=simplify_any(m,w)
            if v is None:
                for k in range(2,min(5,len(w))+1):
                    u=paths.get(play(identity,(m^8,)+w[:k]))
                    if u is not None and len(u)<=k:
                        v=u+w[k:];break
            if v is None:continue
            t=transform(play(s,(m,)),p,c)
            assert t[24:]==target and t[:24] in ci
            sol=tuple(rename[x] for x in v)
            assert len(sol)<=23 and play(t,sol) in frames
            j=ci[t[:24]];offers+=1
            if j not in found or (len(sol),sol)<(len(found[j][0]),found[j][0]):
                found[j]=(sol,i,m,a)
    with (out/'words.tsv').open('w') as f,(out/'provenance.tsv').open('w') as g:
        for j,(w,i,m,a) in sorted(found.items()):
            check(corners[j]+target,w)
            print(j,''.join(format(x,'x') for x in w) or '-',sep='\t',file=f)
            print(j,i,m,a,sha(corners[j]+target),sep='\t',file=g)
    times['transfer_and_dual_replay']=round(time.monotonic()-tick,3)
    (out/'selection.json').write_text(json.dumps(dict(selected_body=target.hex(),parent_row=row,
        selection_move=plan['target_move'],plan_sha256=sha((HERE/'heldout-plan.json').read_bytes())),indent=2)+'\n')
    result=dict(parent_row=row,source_rows=len(words),target_corners=11520,covered=len(found),
        missing=11520-len(found),valid_offers=offers,source_generation_seconds=0,
        source_generation_note='Pre-existing archive; historical generation cost unknown.',
        seconds=times,total_seconds=round(time.monotonic()-start,3),
        scope='One predeclared adjacent body; no new direct solve.')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();main(a.out.resolve())
