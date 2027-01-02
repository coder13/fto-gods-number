"""Reconstruct and independently kernel-check complete frozen-panel families."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from short_receipts import ROOT
from model import solved, moves, frames, play, corner_tree, group_actions
sys.path.insert(0,str(ROOT/'lower/h200'))
from ledger import verify
from run import fmt, parse
from emit_lean_family import packed

HERE=Path(__file__).resolve().parent
ARCHIVE=ROOT/'data/family-wave/reach/complete.txt'
BASE=ROOT/'data/family-wave/bypass/ledgers'
ARCHIVE_SHA='3949cc0f2a149bb9b4b10972f609d722e170dad4387faca8361810dd068076c7'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for part in iter(lambda:f.read(1<<20),b''): h.update(part)
    return h.hexdigest()

def gap_rows():
    return [l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').open()]

def closed_rows():
    rows=gap_rows()
    def keys(file):
        return {tuple(map(int,l.split()[:2])) for l in file.open()}
    direct=keys(HERE/'wave_direct.tsv')
    allkeys=direct|keys(HERE/'extend_gaps.tsv')|keys(HERE/'wave_gaps.tsv')
    for f in HERE.glob('*_hits.tsv'): allkeys.update(keys(f))
    def complete(k):
        return {r for r,x in enumerate(rows) if all((r,int(i)) in k for i in x[3:])}
    return sorted(complete(allkeys)-complete(direct))

def source(row,raw):
    info=verify(row,gzip.compress(raw,mtime=0))
    assert info[2]==gap_rows()[row][0] and info[3]==11520
    body=bytes.fromhex(info[2])
    paths=[parse(s) for s in raw.decode().splitlines()[1:]]
    goals=packed(frames.index(play(c+body,w)) for c,w in zip(sorted(corner_tree()),paths,strict=True))
    cols=',\n'.join(packed(v) for v in zip(*(bytes(w).ljust(23,b'\xff') for w in paths),strict=True))
    ns=f'Construct23Family{row}'
    return f"""import Fto.Lower.GlobalRadius
namespace Fto.Examples.{ns}
open Lower
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def base : State := readSite {packed(solved[:24]+body)}
def goals : Nat := {goals}
def turns : List Nat := [{cols}]
theorem valid : Sliced.good ⟨11520, GlobalFamily.rows base, goals, turns⟩ = true :=
  by decide +kernel
theorem family {{s t : State}} (hs : legal s) (orbit : Orbit.From (· = base) t)
    (hb : Fibre.sameBase s t) : within s 23 :=
  GlobalRadius.cover (n:=23) (r:=0) base (by decide +kernel) goals turns valid (by decide)
    hs ⟨[],t,by decide,orbit,hb⟩
#print axioms family
end Fto.Examples.{ns}
""",info

def checked(row,raw,work):
    text,info=source(row,raw)
    path=work/f'Family{row}.lean'
    path.write_text(text)
    p=subprocess.run(['lean','-j1',str(path)],cwd=ROOT/'lean',capture_output=True,text=True)
    expected=f"'Fto.Examples.Construct23Family{row}.family' depends on axioms: [propext, Classical.choice, Quot.sound]"
    assert p.returncode==0 and ' '.join((p.stdout+p.stderr).split())==expected,(p.stdout+p.stderr)[:1500]
    return text,info

def run(work,ids,out,ring=False,partial_only=False):
    assert digest(ARCHIVE)==ARCHIVE_SHA
    work.mkdir(parents=True,exist_ok=False)
    out.mkdir(parents=True,exist_ok=True)
    rows=gap_rows()
    corners=sorted(corner_tree())
    (work/'complete.txt').symlink_to(ARCHIVE)
    (work/'individual.tsv').symlink_to(BASE/'individual.tsv')
    (work/'model').write_bytes(solved+b''.join(moves+frames+corners)+
                              b''.join(p+c for p,c in group_actions()))
    with (work/'extra.tsv').open('wb') as f:
        f.write((BASE/'extra.tsv').read_bytes())
        repair=HERE/'repair_words.tsv'
        if repair.exists(): f.write(repair.read_bytes())
        for file in [HERE/'extend_gaps.tsv',HERE/'wave_gaps.tsv',*sorted(HERE.glob('*_hits.tsv'))]:
            for line in file.open():
                row,i,w=line.split()
                x=corners[int(i)]+bytes.fromhex(rows[int(row)][0])
                f.write((x.hex()+' '+fmt(tuple(int(m,16) for m in w))+'\n').encode())
    (work/'wanted.txt').write_text(''.join(rows[i][0]+'\n' for i in ids))
    cmd=['c++','-std=c++17','-O3']
    if ring: cmd+=['-DFTO_EXTRA_RING']
    trace=ROOT/'lower/h200/global_trace.cpp'
    if partial_only:
        # Keep missing entries explicit for the positive-only repair search.
        text=trace.read_text()
        assert text.count('if(missing)continue;')==1
        assert text.count("if(p[0]==1)out<<'-';")==1
        text=text.replace('if(missing)continue;','// write partial ledger')
        text=text.replace("if(p[0]==1)out<<'-';","if(!p[0])out<<'?';\n            else if(p[0]==1)out<<'-';")
        trace=work/'partial_trace.cpp'
        trace.write_text(text)
        cmd+=['-I',str(ROOT/'lower/h200')]
    subprocess.run(cmd+[str(trace),'-o',str(work/'trace')],check=True)
    subprocess.run([str(work/'trace')],cwd=work,check=True)
    if partial_only: return {}
    manifest=json.loads((out/'manifest.json').read_text()) if (out/'manifest.json').exists() else {}
    for i in ids:
        path=work/(rows[i][0]+'.txt')
        if not path.exists():
            print('unresolved reconstruction',i,flush=True)
            continue
        raw=path.read_bytes()
        text,info=checked(i,raw,work)
        assert info[2]==rows[i][0] and info[3]==11520
        lean=text.encode()
        for name,data in ((f'{i}.txt.gz',raw),(f'Family{i}.lean.gz',lean)):
            dest=out/name
            compressed=gzip.compress(data,mtime=0)
            if dest.exists(): assert dest.read_bytes()==compressed
            else: dest.write_bytes(compressed)
        manifest[str(i)]=dict(body=rows[i][0],ledger_sha256=sha(raw),
                              lean_sha256=sha(lean),rows=info[3],max_length=info[4],at_23=info[5])
        (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
        print('verified full family',i,flush=True)
    return manifest

def check_bundle(out):
    manifest=json.loads((out/'manifest.json').read_text())
    assert len({v['body'] for v in manifest.values()})==len(manifest)
    rows=gap_rows()
    for k,v in manifest.items():
        assert v['body']==rows[int(k)][0] and v['rows']==11520 and v['max_length']<=23
    with tempfile.TemporaryDirectory() as name:
        work=Path(name)
        for label,info in manifest.items():
            i=int(label)
            raw=gzip.decompress((out/f'{i}.txt.gz').read_bytes())
            text=gzip.decompress((out/f'Family{i}.lean.gz').read_bytes())
            assert sha(raw)==info['ledger_sha256'] and sha(text)==info['lean_sha256']
            regenerated,_=checked(i,raw,work)
            assert regenerated.encode()==text
            print('verified bundle family',i,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--work',type=Path)
    ap.add_argument('--out',type=Path)
    ap.add_argument('--closed',action='store_true')
    ap.add_argument('--check',action='store_true')
    ap.add_argument('--missing',action='store_true')
    ap.add_argument('--ring',action='store_true')
    ap.add_argument('--partial-only',action='store_true')
    ap.add_argument('rows',type=int,nargs='*')
    a=ap.parse_args()
    assert a.out
    if a.check: check_bundle(a.out.resolve())
    else:
        assert a.work
        ids=closed_rows() if a.closed else a.rows
        if a.missing:
            existing=json.loads((a.out/'manifest.json').read_text()) if (a.out/'manifest.json').exists() else {}
            ids=[i for i in ids if str(i) not in existing]
        assert len(set(ids))==len(ids)
        if ids: run(a.work.resolve(),ids,a.out.resolve(),a.ring,a.partial_only)
        else: print('No missing families selected.')
