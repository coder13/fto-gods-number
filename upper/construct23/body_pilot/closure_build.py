"""Materialize the screened universal one-turn transfers in canonical frames."""
import gzip,hashlib,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves,identity,step,play,frames,corner_tree
from neighbor_transfer import simplify_any,body_image
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check

def sha(b):return hashlib.sha256(b).hexdigest()
def main(out):
    tick=time.monotonic()
    screen=json.loads((HERE/'one-turn-screen.json').read_text())
    manifest=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    out.mkdir(parents=True,exist_ok=False)
    for n,candidate in enumerate(screen['candidates']):
        target=bytes.fromhex(candidate['body'])
        row,m=min(candidate['sources'],key=lambda x:(int(x[0]),x[1]))
        rec=manifest[row];body=bytes.fromhex(rec['body'])
        raw=gzip.decompress((HERE.parent/'families/bundle'/f'{row}.txt.gz').read_bytes())
        assert sha(raw)==rec['ledger_sha256']
        lines=raw.decode().splitlines()
        assert lines[0]==f'FTO1 {body.hex()}' and len(lines)==11521
        b=play(bytes(24)+body,(m,))[24:]
        p,c=next((p,c) for p,c in ACTIONS if body_image(b,p,c)==target)
        inv=bytes(p.index(j) for j in identity)
        rename=tuple(moves.index(step(inv,step(q,p))) for q in moves)
        folder=out/str(n);folder.mkdir()
        found={}
        for i,(corner,w) in enumerate(zip(corners,lines[1:],strict=True)):
            word=tuple(int(x,16) for x in w) if w!='-' else ()
            assert len(word)<=23 and play(corner+body,word) in frames
            sol=simplify_any(m,word)
            assert sol is not None
            s=transform(play(corner+body,(m,)),p,c)
            assert s[24:]==target and s[:24] in ci
            v=tuple(rename[x] for x in sol)
            assert len(v)<=23 and play(s,v) in frames
            check(s,v)
            j=ci[s[:24]]
            assert j not in found
            found[j]=(v,i)
        assert len(found)==11520
        with (folder/'words.tsv').open('w') as f,(folder/'provenance.tsv').open('w') as g:
            for j,(w,i) in sorted(found.items()):
                print(j,''.join(format(x,'x') for x in w) or '-',sep='\t',file=f)
                print(j,row,i,m,sep='\t',file=g)
        (folder/'selection.json').write_text(json.dumps(dict(selected_body=target.hex(),
            parent_row=row,incoming_move=m,source_ledger_sha256=rec['ledger_sha256'],
            screen_sha256=sha((HERE/'one-turn-screen.json').read_bytes())),indent=2)+'\n')
        print('built',n,'source',row,'move',m,flush=True)
    print('seconds',round(time.monotonic()-tick,3))
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);main(p.parse_args().out.resolve())
