"""Join frozen target prefixes to intermediate states of source certificates."""
import argparse,collections,gzip,hashlib,json,mmap,struct,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE/'body_pilot'),str(HERE),str(ROOT/'lower/h200')]
from model import identity,moves,step,play,undo,allow,corner_tree,frames
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check
from wave_neighbor_cover import bundles
from universal_corners import word,fmt

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--native',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--depth',type=int,choices=(2,3),default=2)
    p.add_argument('--sample',type=int,default=0)
    p.add_argument('--improved',type=Path,help='Sparse exact-rewrite ledger overlay')
    a=p.parse_args();t0=time.monotonic()
    overlay=collections.defaultdict(dict)
    overlay_hash=None
    if a.improved:
        raw=a.improved.read_bytes();overlay_hash=sha(raw)
        for l in raw.decode().splitlines():
            r,i,w=l.split('\t');overlay[r][int(i)]=w
    panel=HERE/'symbolic-targets'
    targets={k:bytes.fromhex(v) for k,v in (l.split() for l in (panel/'long/residual.tsv').read_text().splitlines())}
    if a.sample:
        assert 0<a.sample<=len(targets)
        selected=sorted(targets,key=lambda k:sha(b'trajectory-panel-v1'+targets[k]))[:a.sample]
        targets={k:targets[k] for k in selected}
    keys=sorted(targets)
    corners=sorted(corner_tree())
    paths=[]
    def visit(s,w):
        paths.append((w,s))
        if len(w)<a.depth:
            for m in range(16):
                if not w or allow[16*w[-1]+m]:visit(step(s,moves[m]),w+(m,))
    visit(identity,())
    assert len(paths)<=4096
    renames=[]
    for p,c in ACTIONS:
        inv=bytes(p.index(i) for i in identity)
        rename=tuple(moves.index(step(inv,step(m,p))) for m in moves)
        assert all(step(moves[m],p)==step(p,moves[rename[m]]) for m in range(16))
        assert {transform(f,p,c) for f in frames}==set(frames)
        renames.append(tuple(rename.index(i) for i in range(16)))
    with tempfile.TemporaryDirectory(prefix='fto-trajectories-') as td:
        d=Path(td)
        with (d/'model').open('wb') as f:
            f.write(b''.join(moves));f.write(struct.pack('<I',len(paths)))
            for w,p in paths:f.write(bytes([len(w)])+p)
        (d/'corners').write_bytes(b''.join(corners))
        with (d/'targets').open('wb') as f:
            f.write(struct.pack('<I',len(keys)*len(ACTIONS)))
            for key in keys:
                for p,c in ACTIONS:f.write(transform(targets[key],p,c))
        rows=[];hashes={}
        with (d/'sources').open('wb') as f:
            f.write(struct.pack('<I',282))
            for folder in bundles(282):
                for row,rec in sorted(json.loads((folder/'manifest.json').read_text()).items()):
                    raw=gzip.decompress((folder/f'{row}.txt.gz').read_bytes())
                    assert sha(raw)==rec['ledger_sha256'] and row not in hashes
                    hashes[row]=sha(raw);lines=raw.decode().splitlines()
                    body=bytes.fromhex(rec['body'])
                    assert lines[0]=='FTO1 '+body.hex() and len(lines)==11521
                    rows.append((row,body))
                    f.write(body)
                    for i,w in enumerate(lines[1:]):
                        w=overlay[row].get(i,w)
                        w=word(w) if w!='-' else ()
                        assert len(w)<=23
                        f.write(bytes([len(w)])+bytes(w)+bytes(23-len(w)))
        assert len(rows)==282
        prep=time.monotonic()-t0
        proc=subprocess.run([str(a.native),*(str(d/n) for n in
            ('model','targets','sources','corners','matches'))],check=True,capture_output=True,text=True)
        elapsed=time.monotonic()-t0-prep
        found={};verified=0;false_hash=0;interior=0
        with (d/'sources').open('rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as src:
            with (d/'matches').open('rb') as hits:
                while chunk:=hits.read(20*10000):
                    assert len(chunk)%20==0
                    for r,i,j,ti,pi in struct.iter_unpack('<IIIII',chunk):
                        key=keys[ti//len(ACTIONS)];g=ti%len(ACTIONS)
                        offset=4+r*(36+11520*24)+36+i*24
                        length=src[offset];w=tuple(src[offset+1:offset+1+length])
                        row,body=rows[r]
                        p,c=ACTIONS[g];prefix=paths[pi][0]
                        target=transform(targets[key],p,c)
                        mid=play(corners[i]+body,w[:j])
                        if play(target,prefix)!=mid:
                            false_hash+=1;continue
                        v=tuple(renames[g][m] for m in prefix+w[j:])
                        assert len(v)<=23 and play(targets[key],v) in frames
                        verified+=1;interior+=j>0
                        record=(v,row,i,j,g,prefix,w)
                        if key not in found or (len(v),v)<(len(found[key][0]),found[key][0]):
                            found[key]=record
    for k,(w,*_) in found.items():check(targets[k],w)
    total=time.monotonic()-t0
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'solutions.tsv').write_text(''.join(
        f'{k}\t{fmt(v)}\t{r}\t{i}\t{j}\t{g}\t{fmt(p)}\t{fmt(w)}\n'
        for k,(v,r,i,j,g,p,w) in sorted(found.items())))
    (a.output/'sources.json').write_text(json.dumps(hashes,indent=2,sort_keys=True)+'\n')
    (a.output/'residual.tsv').write_text(''.join(f'{k}\t{targets[k].hex()}\n' for k in keys if k not in found))
    report=dict(targets=len(keys),depth=a.depth,sample=a.sample,overlay_sha256=overlay_hash,source_bodies=len(rows),prefixes=len(paths),
        native=proc.stderr.strip(),exact_matches=verified,interior_matches=interior,
        hash_false_positives=false_hash,solved=len(found),residual=len(keys)-len(found),
        seconds=dict(preparation=round(prep,3),native=round(elapsed,3),
                     audit=round(total-prep-elapsed,3)),
        scope='Target prefixes joined to any intermediate state of the stage-282 recorded solutions. Exact full-state checks and dual replay. Sample selection uses a fixed state hash. No global novelty claim.')
    (a.output/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)
if __name__=='__main__':main()
