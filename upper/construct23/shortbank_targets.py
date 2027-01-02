"""Target-owned short-source certificates using bounded projected joins.

Sources use recorded ≤18-turn words, improved by exact site rewrites.
Search radii are capped at 7 and charged against the source word length.
The native hash join is only a filter. Every match is checked on full states.
"""
import argparse,collections,json,struct,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(ROOT/'lower/h200')]
from model import solved,identity,moves,step,play,undo,allow,corner_tree,frames
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check
from universal_corners import word,fmt

def paths(depth):
    out=[]
    def visit(p,w):
        out.append((w,p[24:]))
        if len(w)<depth:
            for m in range(16):
                if not w or allow[16*w[-1]+m]:visit(step(p,moves[m]),w+(m,))
    visit(identity,())
    return out

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('bank',type=Path);ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--native',type=Path,required=True)
    a=ap.parse_args();t0=time.monotonic()
    targets={k:bytes.fromhex(s) for k,s in (l.split() for l in
             (HERE/'symbolic-targets/rewrite/residual.tsv').read_text().splitlines())}
    bybody=collections.defaultdict(list)
    for k,s in targets.items():bybody[s[24:]].append(k)
    bodies=sorted(bybody)
    srcbody={k:bytes.fromhex(v) for k,v in json.loads((a.bank/'bodies.json').read_text()).items()}
    srcwords=collections.defaultdict(dict)
    for l in (a.bank/'words.tsv').read_text().splitlines():
        r,i,w=l.split('\t');srcwords[r][int(i)]=word(w) if w!='-' else ()
    corners=sorted(corner_tree());ci={v:i for i,v in enumerate(corners)}
    groups=collections.defaultdict(list)
    for r,ws in srcwords.items():
        radius=min(7,23-min(map(len,ws.values())))
        if radius>=5:groups[radius].append(r)
    assert set(groups)<=set((5,6,7))
    images=[bytes(c[b[j-24]] for j in p[24:]) for b in bodies for p,c in ACTIONS]
    renames=[]
    for p,c in ACTIONS:
        inv=bytes(p.index(i) for i in identity)
        rename=tuple(moves.index(step(inv,step(m,p))) for m in moves)
        assert all(step(moves[m],p)==step(p,moves[rename[m]]) for m in range(16))
        assert {transform(f,p,c) for f in frames}==set(frames)
        renames.append(tuple(rename.index(i) for i in range(16)))
    prep=time.monotonic()-t0
    found={};stats={}
    with tempfile.TemporaryDirectory(prefix='fto-shortjoin-') as td:
        d=Path(td)
        (d/'images').write_bytes(b''.join(images))
        rev=paths(3)
        (d/'rev').write_bytes(b''.join(p for w,p in rev))
        for radius,rows in sorted(groups.items(),reverse=True):
            rows.sort();fwd=paths(radius-3)
            (d/'sources').write_bytes(b''.join(srcbody[r] for r in rows))
            (d/'fwd').write_bytes(b''.join(p for w,p in fwd))
            proc=subprocess.run([str(a.native),str(d/'sources'),str(d/'fwd'),
                str(d/'images'),str(d/'rev'),str(d/'matches')],check=True,capture_output=True,text=True)
            count=verified=0
            with (d/'matches').open('rb') as f:
                while chunk:=f.read(24*10000):
                    assert len(chunk)%24==0
                    for ref,image,ri in struct.iter_unpack('<QQQ',chunk):
                        si,fi=ref>>32,ref&0xffffffff
                        row=rows[si];u=fwd[fi][0];q=rev[ri][0]
                        route=u+tuple(undo(q))
                        if len(route)>radius:continue
                        bi,g=divmod(image,len(ACTIONS));p,c=ACTIONS[g]
                        # Native hashes are never trusted.
                        mid=play(bytes(24)+srcbody[row],u+tuple(undo(q)))[24:]
                        if mid!=images[image]:continue
                        count+=1
                        for key in bybody[bodies[bi]]:
                            t=transform(targets[key],p,c)
                            prior=play(t,undo(route))
                            assert prior[24:]==srcbody[row]
                            idx=ci.get(prior[:24])
                            w=srcwords[row].get(idx)
                            if w is None or len(w)+len(route)>23:continue
                            v=tuple(renames[g][m] for m in tuple(undo(route))+w)
                            assert play(targets[key],v) in frames
                            verified+=1
                            rec=(v,row,idx,route,g,w)
                            if key not in found or (len(v),v)<(len(found[key][0]),found[key][0]):
                                found[key]=rec
            stats[radius]=dict(source_bodies=len(rows),forward_paths=len(fwd),
                reverse_paths=len(rev),native=proc.stderr.strip(),exact_body_joins=count,
                affordable_full_state_routes=verified)
    search=time.monotonic()-t0-prep
    for k,(w,*_) in found.items():check(targets[k],w)
    verify=time.monotonic()-t0-prep-search
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'solutions.tsv').write_text(''.join(
      f'{k}\t{fmt(v)}\t{row}\t{i}\t{fmt(route)}\t{g}\t{fmt(w)}\n'
      for k,(v,row,i,route,g,w) in sorted(found.items())))
    (a.output/'residual.tsv').write_text(''.join(f'{k}\t{s.hex()}\n'
      for k,s in sorted(targets.items()) if k not in found))
    r=dict(targets=len(targets),target_bodies=len(bodies),groups=stats,solved=len(found),
      residual=len(targets)-len(found),seconds=dict(preparation=round(prep,3),
      search=round(search,3),dual_replay=round(verify,3)),
      scope='Recorded short source words plus bounded ordinary routes. Hash joins checked on full states, positives dual-replayed. No global novelty claim.')
    (a.output/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r),flush=True)
if __name__=='__main__':main()
