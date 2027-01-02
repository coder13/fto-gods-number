"""Kernel-check the partial original-archive target without claiming its gaps."""
import argparse,gzip,hashlib,json,subprocess,sys,tempfile,time
from contextlib import redirect_stdout
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(ROOT/'upper'),str(HERE.parent),str(ROOT/'lower/h200')]
from model import corner_tree,frames,play
from extend23 import check
from sliced import batch

def sha(b):return hashlib.sha256(b).hexdigest()
def main(out,compile):
    tick=time.monotonic();out.mkdir(exist_ok=False)
    body=bytes.fromhex(json.loads((HERE/'original-two-target/selection.json').read_text())['selected_body'])
    corners=sorted(corner_tree());words={};origins={}
    for name in ('original-two-target/words.tsv','original-two-receipts.tsv'):
        for l in (HERE/name).read_text().splitlines():
            i,w,*_=l.split();i=int(i)
            assert i not in words
            words[i]=tuple(int(c,16) for c in w) if w!='-' else ()
            origins[i]=name
    records=[]
    for i,w in sorted(words.items()):
        s=corners[i]+body
        assert len(w)<=23 and play(s,w) in frames
        goal=check(s,w)
        records.append((int.from_bytes(s,'little'),w,frames.index(goal)))
    missing=sorted(set(range(11520))-words.keys())
    (out/'indices.tsv').write_text(''.join(f'{j}\t{i}\n' for j,i in enumerate(sorted(words))))
    mask=bytearray(1440)
    for i in missing:mask[i//8]|=1<<(i%8)
    (out/'missing.bin').write_bytes(mask)
    hashes={};timings={}
    with tempfile.TemporaryDirectory(prefix='fto-original-partial-') as td:
        for part,lo in enumerate(range(0,len(records),256*9)):
            name=f'OriginalPartial{part}'
            path=Path(td)/(name+'.lean')
            with path.open('w') as f,redirect_stdout(f):
                print(f'import Fto.Sliced\nnamespace Fto.Sliced.{name}\nset_option maxHeartbeats 500000000\nset_option maxRecDepth 30000')
                for j in range(lo,min(lo+256*9,len(records)),256):
                    n=f'B{j//256}'
                    batch(records[j:j+256],n)
                    print(f'''theorem bound{j//256} (i : Fin {n}.count) :
    within (lane {n}.start i.val) 23 := by
  have h := {n}Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound {n} h.2 i) (by decide +kernel)''')
                print(f'end Fto.Sliced.{name}')
                for j in range(lo,min(lo+256*9,len(records)),256):
                    print(f'#print axioms Fto.Sliced.{name}.bound{j//256}')
            raw=path.read_bytes();hashes[name]=sha(raw)
            (out/(name+'.lean.gz')).write_bytes(gzip.compress(raw,mtime=0))
            if compile:
                t=time.monotonic()
                p=subprocess.run(['lake','env','lean','-j1',str(path)],cwd=ROOT/'lean',capture_output=True,text=True)
                log=p.stdout+p.stderr
                assert p.returncode==0,(name,log[:2000])
                lines=log.splitlines()
                assert len(lines)==len(range(lo,min(lo+256*9,len(records)),256))
                assert all('depends on axioms: [propext, Classical.choice, Quot.sound]' in l for l in lines)
                timings[name]=round(time.monotonic()-t,3)
                print('checked',name,timings[name],flush=True)
    result=dict(body=body.hex(),checked_lanes=len(records),unresolved=len(missing),
        index_order='indices.tsv: packed lane ordinal to sorted corner_tree index',
        mask='missing.bin: little bit order, 1 unresolved',mask_sha256=sha(mask),
        sources=hashes,lean_compiled=compile,seconds=round(time.monotonic()-tick,3),
        timings=timings,scope='Only the listed lanes, no complete-body or global theorem.')
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('sources','timings')},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--compile',action='store_true')
    a=p.parse_args();main(a.out.resolve(),a.compile)
