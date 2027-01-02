"""Replay, deduplicate and kernel-check the partial neighboring-body bank."""
import argparse,gzip,hashlib,json,os,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from prepare import table
from model import corner_tree,play,frames
from extend23 import check
from finalize import canonical
from certify import generate

def sha(s):return hashlib.sha256(s).hexdigest()
def main(folder,work,compile,stem):
    tick=time.monotonic()
    body=bytes.fromhex(json.loads((folder/'selection.json').read_text())['selected_body'])
    corners=sorted(corner_tree())
    entries=[l.split() for l in (folder/'words.tsv').read_text().splitlines()]
    states={};keys=set()
    for i,w in entries:
        s=corners[int(i)]+body;v=tuple(int(c,16) for c in w)
        assert len(v)<=23 and play(s,v) in frames
        check(s,v)
        k=sha(s);key=canonical(s)
        assert k not in states and key not in keys
        states[k]=(s,w);keys.add(key)
    prior=HERE.parent/'residual23'
    indexed={bytes.fromhex(l) for l in gzip.decompress((prior/'local-indexed.tsv.gz').read_bytes()).decode().splitlines()}
    from neighbor_seeds import ACTIONS
    from extend_gaps import transform
    global_keys=set(json.loads(gzip.decompress((prior/'fresh/target11-manifest.json.gz').read_bytes()))['universe'])
    overlap_global=sum(sha(min(transform(s,p,c) for p,c in ACTIONS)) in global_keys for s,w in states.values())
    panels=set()
    for name in ('targets.tsv','fresh/targets.tsv','independent/targets.tsv'):
        panels.update(canonical(bytes.fromhex(v)) for _,v in (l.split() for l in (prior/name).read_text().splitlines()))
    audit=dict(oriented_states=len(states),distinct_full_state_orbits=len(keys),
        overlap_frozen_index=len(keys&indexed),overlap_frozen_panels=len(keys&panels),
        overlap_frozen_global=overlap_global,
        scope='Frozen residual23 inventories only; other workers’ changing coverage excluded.')
    (folder/'targets.tsv').write_text(''.join(f'{k}\t{s.hex()}\n' for k,(s,w) in sorted(states.items())))
    (folder/'solutions.tsv').write_text(''.join(f'{k}\t{w}\n' for k,(s,w) in sorted(states.items())))
    work.mkdir(parents=True,exist_ok=False)
    archive=folder/'lean';archive.mkdir(exist_ok=True)
    ids=sorted(states)
    hashes={};timings={}
    for part,offset in enumerate(range(0,len(ids),256)):
        subset=set(ids[offset:offset+256])
        t=work/f'Part{part}-targets.tsv';w=work/f'Part{part}-words.tsv'
        t.write_text(''.join(f'{k}\t{states[k][0].hex()}\n' for k in sorted(subset)))
        w.write_text(''.join(f'{k}\t{states[k][1]}\n' for k in sorted(subset)))
        name=f'{stem}Part{part}'
        src=generate([w],t,name)
        raw=src.encode();hashes[name]=sha(raw)
        path=work/(name+'.lean');path.write_bytes(raw)
        (archive/(name+'.lean.gz')).write_bytes(gzip.compress(raw,mtime=0))
        if compile:
            start=time.monotonic()
            p=subprocess.run(['lake','env','lean','-j1',str(path)],cwd=ROOT/'lean',capture_output=True,text=True)
            assert p.returncode==0,(name,p.stdout,p.stderr)
            lines=(p.stdout+p.stderr).splitlines()
            assert len(lines)==(len(subset)+15)//16
            assert all('depends on axioms: [propext, Classical.choice, Quot.sound]' in l for l in lines)
            timings[name]=round(time.monotonic()-start,3)
            print('checked',name,timings[name],flush=True)
    (archive/'manifest.json').write_text(json.dumps(hashes,indent=2)+'\n')
    audit.update(lean_compiled=compile,lean_seconds=timings,seconds=round(time.monotonic()-tick,3))
    (folder/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('work',type=Path)
    p.add_argument('--compile',action='store_true');p.add_argument('--stem',default='Neighbor6576')
    a=p.parse_args();main(a.folder.resolve(),a.work.resolve(),a.compile,a.stem)
