"""Transport existing exact indexed and panel witnesses into a pending family."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,identity,moves,step,play,frames
from neighbor_seeds import ACTIONS
from neighbor_transfer import body_image
from extend_gaps import transform
from extend23 import check

def sha(b):return hashlib.sha256(b).hexdigest()
def load_records():
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    corners=sorted(corner_tree());records=[]
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*sorted(TOP.glob('*_hits.tsv'))]:
        for line in f.read_text().splitlines():
            r,i,w=line.split();r,i=int(r),int(i)
            records.append((corners[i]+bytes.fromhex(rows[r][0]),tuple(int(c,16) for c in w),f'{f.name}:{r}:{i}'))
    for panel in (TOP/'residual23',TOP/'residual23/fresh',TOP/'residual23/independent'):
        states=dict(l.split() for l in (panel/'targets.tsv').read_text().splitlines())
        banks={}
        for line in (panel/'final.tsv').read_text().splitlines()[1:]:
            k,_,stage=line.split()
            if stage not in banks:banks[stage]=dict(l.split() for l in (panel/stage).read_text().splitlines())
            records.append((bytes.fromhex(states[k]),tuple(int(c,16) for c in banks[stage][k]),f'{panel.name}/{stage}:{k}'))
    return records

def main(folder,records=None):
    selected=bytes.fromhex(json.loads((folder/'selection.json').read_text())['selected_body'])
    targets=dict(l.split() for l in (folder/'targets.tsv').read_text().splitlines())
    wanted={bytes.fromhex(s):k for k,s in targets.items()}
    assert all(sha(s)==k and s[24:]==selected for s,k in wanted.items())
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    corners=sorted(corner_tree())
    # Invert each symmetry on the selected body once. This avoids scanning
    # all 576 actions for every indexed or panel body.
    from collections import defaultdict
    maps=defaultdict(list)
    for p,c in ACTIONS:
        invcol=bytes(c.index(j) for j in identity)
        b=bytearray(36)
        for j in range(24,60):b[p[j]-24]=invcol[selected[j-24]]
        inv=bytes(p.index(j) for j in identity)
        rename=tuple(moves.index(step(inv,step(m,p))) for m in moves)
        maps[bytes(b)].append((p,c,rename))
    def mappings(body):return maps.get(body,())
    found={}
    def offer(s,w,source):
        for p,c,rename in mappings(s[24:]):
            t=transform(s,p,c)
            k=wanted.get(t)
            if k is None:continue
            v=tuple(rename[m] for m in w)
            if k in found and (len(found[k][0]),found[k][0])<=(len(v),v):continue
            assert len(v)<=23 and play(t,v) in frames
            check(t,v);found[k]=(v,source)
    if records is None:records=load_records()
    for s,w,source in records:
        if mappings(s[24:]):offer(s,w,source)
    # Query complete-family ledgers at the requested states. For each
    # compatible entrance, reverse the symmetry and moves before looking up
    # the one source corner. This avoids a full corner scan per entrance.
    import gzip
    from wave_neighbor_cover import bundles
    from neighbor_transfer import ball,simplify_any
    from two_entry_screen import replacement
    corners=sorted(corner_tree())
    ci={c:i for i,c in enumerate(corners)}
    paths=ball(4)
    families=[(f,False) for f in bundles(None)]
    families.insert(0,(TOP/'families/bundle',True))
    local=json.loads((TOP/'residual23/local-bundle-manifest.json').read_text())
    for directory,is_local in families:
        manifest=local if is_local else json.loads((directory/'manifest.json').read_text())
        for row,rec in manifest.items():
            b=bytes.fromhex(rec['body'])
            for pair in [*((m,) for m in range(16)),
                         *((a,z) for a in range(16) for z in range(16) if a%8!=z%8)]:
                moved=play(bytes(24)+b,pair)[24:]
                routes=maps.get(moved,())
                if not routes:continue
                raw=gzip.decompress((directory/f'{row}.txt.gz').read_bytes())
                assert sha(raw)==rec['ledger_sha256']
                lines=raw.decode().splitlines()
                assert lines[0]=='FTO1 '+b.hex() and len(lines)==11521
                for p,c,rename in routes:
                    ip=tuple(p.index(j) for j in identity)
                    ic=bytes(c.index(j) for j in identity)
                    for target,k in wanted.items():
                        if k in found and len(found[k][0])<22:continue
                        y=transform(target,ip,ic)
                        src=play(y,tuple(m^8 for m in reversed(pair)))
                        assert src[24:]==b
                        i=ci.get(src[:24])
                        if i is None:continue
                        w=tuple(int(x,16) for x in lines[i+1]) if lines[i+1]!='-' else ()
                        if len(pair)==1:
                            v=simplify_any(pair[0],w)
                        else:
                            v=tuple(m^8 for m in reversed(pair))+w if len(w)<=21 else replacement(paths,pair,w)
                        if v is None:continue
                        v=tuple(rename[m] for m in v)
                        if k in found and (len(found[k][0]),found[k][0])<=(len(v),v):continue
                        assert len(v)<=23 and play(target,v) in frames
                        check(target,v)
                        found[k]=(v,f'{directory.parent.name}/{row}:{i}:entrance={pair}')
    (folder/'prefill.tsv').write_text(''.join(f"{k}\t{''.join(format(m,'x') for m in w)}\n" for k,(w,_) in sorted(found.items())))
    (folder/'prefill-provenance.json').write_text(json.dumps({k:src for k,(_,src) in sorted(found.items())},indent=2)+'\n')
    print('prefilled',len(found),'of',len(targets),flush=True)
if __name__=='__main__':
    records=load_records()
    for arg in sys.argv[1:]:main(Path(arg).resolve(),records)
