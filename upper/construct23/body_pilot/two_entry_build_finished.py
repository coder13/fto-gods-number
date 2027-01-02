"""Materialize complete oriented unions from the frozen two-entry screen."""
import gzip,hashlib,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves,identity,step,play,frames,corner_tree
from neighbor_transfer import ball,body_image
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check
from two_entry_screen import replacement

def sha(b):return hashlib.sha256(b).hexdigest()
def main(out):
    tick=time.monotonic();out.mkdir(parents=True,exist_ok=False)
    report=json.loads((HERE/'two-entry-union.json').read_text())['reports']
    bank=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    paths=ball(4);cache={}
    finish={r['candidate']:r for r in json.loads((HERE/'two-entry-finish/result.json').read_text())['reports']}
    for n,r in enumerate(report):
        if n not in finish or finish[n]['remaining']:continue
        target=bytes.fromhex(r['body']);found={}
        folder=out/str(n);folder.mkdir()
        for row,pair,act in r['greedy_sources']:
            pair=tuple(pair)
            if row not in cache:
                raw=gzip.decompress((HERE.parent/'families/bundle'/f'{row}.txt.gz').read_bytes())
                assert sha(raw)==bank[row]['ledger_sha256']
                lines=raw.decode().splitlines()
                cache[row]=(bytes.fromhex(bank[row]['body']),
                    [tuple(int(c,16) for c in w) if w!='-' else () for w in lines[1:]])
            body,words=cache[row];p,c=ACTIONS[act]
            assert body_image(play(bytes(24)+body,pair)[24:],p,c)==target
            inv=bytes(p.index(j) for j in identity)
            rename=tuple(moves.index(step(inv,step(q,p))) for q in moves)
            back=tuple(m^8 for m in reversed(pair))
            for i,(corner,w) in enumerate(zip(corners,words,strict=True)):
                sol=back+w if len(w)<=21 else replacement(paths,pair,w)
                if sol is None:continue
                state=transform(play(corner+body,pair),p,c)
                assert state[24:]==target and state[:24] in ci
                j=ci[state[:24]]
                if j in found:continue
                v=tuple(rename[x] for x in sol)
                assert len(v)<=23 and play(state,v) in frames
                check(state,v)
                found[j]=(v,row,i,pair,act)
        with (HERE/f'two-entry-finish/{n}.tsv').open() as f:
            for line in f:
                i,w,row,q=line.split()
                i=int(i);assert i not in found
                word=tuple(int(x,16) for x in w) if w!='-' else ()
                state=corners[i]+target
                assert len(word)<=23 and play(state,word) in frames
                check(state,word)
                found[i]=(word,'finish:'+row,i,tuple(int(x,16) for x in q) if q!='-' else (),-1)
        assert len(found)==11520,(n,len(found))
        with (folder/'words.tsv').open('w') as f,(folder/'provenance.tsv').open('w') as g:
            for j,(w,row,i,pair,act) in sorted(found.items()):
                print(j,''.join(format(x,'x') for x in w) or '-',sep='\t',file=f)
                print(j,row,i,','.join(map(str,pair)),act,sep='\t',file=g)
        (folder/'selection.json').write_text(json.dumps(dict(selected_body=target.hex(),
            union_report_index=n,report_sha256=sha((HERE/'two-entry-union.json').read_bytes())),indent=2)+'\n')
        print('built',n,flush=True)
    print('seconds',round(time.monotonic()-tick,3))
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);main(p.parse_args().out.resolve())
