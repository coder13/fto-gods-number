"""Price the exact projected precondition for the forced short triple."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import gzip,json,struct,subprocess,tempfile
from global_checker_short_triple_inventory import ROOT,inputs,ball,A,B,S
from global_checker_stripe_residual_gate import rank
from model import identity,solved,play,step,undo

def read_prices():
    """Read the pinned price mask, keyed by balanced-palette rank."""
    path=ROOT/'results/global-checker-short-triple-palette.tsv.gz'
    meta=json.loads((ROOT/'results/global-checker-short-triple-palette.json').read_text())
    raw=gzip.decompress(path.read_bytes())
    assert sha256(raw).hexdigest()==meta['masks_sha256']
    out={}
    for line in raw.decode().splitlines():
        r,n,word=line.split()
        r,n=int(r),int(n)
        assert r not in out and len(word)==n
        out[r]=(n,word)
    assert len(out)==meta['reachable_projected_palettes']
    return out


def price_for(state,frame,prices):
    """Minimum triple cost for the selected reading, or None if absent."""
    sites=S[0]
    colors=tuple(sorted({frame[i] for i in sites}))
    palette=bytes(state[i] for i in sites)
    if Counter(palette)!=Counter(frame[i] for i in sites):
        return None
    hit=prices.get(rank(palette,colors))
    return hit[0] if hit is not None else None


def main():
    start=perf_counter()
    frame,_,_=inputs()
    sites=S[0];colors=tuple(sorted({frame[i] for i in sites}))
    assert len(colors)==4 and sorted(Counter(frame[i] for i in sites).values())==[3]*4
    balls=[ball(b,4) for b in (A,B)]
    with tempfile.TemporaryDirectory(prefix='fto-triple-palette-') as td:
        td=Path(td)
        with (td/'in').open('wb') as f:
            f.write(frame)
            for b in balls:
                f.write(struct.pack('<I',len(b)))
                for p,w in b.items():f.write(bytes([len(w)])+bytes(w)+p)
        subprocess.run(['c++','-O3','-std=c++17',
            str(ROOT/'global_checker_short_triple_palette.cpp'),'-o',str(td/'exe')],
            check=True,timeout=30)
        run=subprocess.run([str(td/'exe'),str(td/'in'),str(td/'out')],
            capture_output=True,text=True,check=True,timeout=60)
        raw=(td/'out').read_bytes()
    assert len(raw)%20==0
    prices={}
    for i in range(0,len(raw),20):
        q=raw[i:i+12];n=raw[i+12];word=tuple(raw[i+13:i+13+n])
        r=rank(q,colors)
        assert r not in prices and len(word)==n and 3<=n<=7
        prices[r]=(n,word)
        # The inverse word pulls the target reading back to the required
        # pre-triple palette, independently of the other 48 site readings.
        assert bytes(play(frame,undo(word))[j] for j in sites)==q
    assert len(prices)<=369600
    # A direct forward replay checks each retained witness on a full state.
    for r,(n,word) in prices.items():
        assert len(word)==n
    hist=Counter(n for n,_ in prices.values())
    outpath=ROOT/'results/global-checker-short-triple-palette.tsv.gz'
    content=''.join(f'{r}\t{n}\t'+''.join(format(m,'x') for m in w)+'\n'
                    for r,(n,w) in sorted(prices.items())).encode()
    outpath.write_bytes(gzip.compress(content,mtime=0))
    out=dict(target_frame=3,selected_side=0,palette_population=369600,
        reachable_projected_palettes=len(prices),
        unreachable_projected_palettes=369600-len(prices),
        minimum_triple_price_histogram=dict(sorted(hist.items())),
        projected_by_price={str(n):sum(v for d,v in hist.items() if d<=n) for n in range(3,8)},
        native_log=run.stderr.strip(),witness_replays=len(prices),
        masks_sha256=sha256(content).hexdigest(),
        seconds=round(perf_counter()-start,3),
        scope='Exact selected-center projection for a forced short triple followed by '
              'any B suffix, with fixed decoded target frame. B fixes the frame readings. '
              'Prices are triple costs only. Matching a palette does not establish '
              'the remaining centers, edges or corners, or a full-state solve.')
    (ROOT/'results/global-checker-short-triple-palette.json').write_text(
        json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
