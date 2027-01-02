"""Build the checked union theorem from the archived full-family modules."""
import argparse,gzip,hashlib,json,os,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;TOP=HERE.parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from wave_neighbor_cover import bundles

def sha(b):return hashlib.sha256(b).hexdigest()
def source(ids):
    imports=''.join(f'import Family{r}\n' for r in ids)
    bases=',\n  '.join(f'Fto.Examples.Construct23Family{r}.base' for r in ids)
    cases=' | '.join('rfl' for _ in ids)
    branches=''.join(f'  · exact Fto.Examples.Construct23Family{r}.family hs ht hb\n' for r in ids)
    return imports+f"""
/-! The certified family union. The global covering obligation remains explicit. -/
namespace Fto.Construct23Pooled
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def bases : List State := [
  {bases}]

def Covered (s : State) : Prop :=
  ∃ b ∈ bases, ∃ t, Orbit.From (· = b) t ∧ Fibre.sameBase s t

theorem covered {{s : State}} (hs : legal s) (h : Covered s) : within s 23 := by
  obtain ⟨b, hm, t, ht, hb⟩ := h
  simp only [bases, List.mem_cons, List.not_mem_nil, or_false] at hm
  rcases hm with {cases}
{branches}
theorem upper_if_cover (h : ∀ s, legal s → Covered s) : upper 23 :=
  fun s hs => covered hs (h s hs)

#print axioms covered
#print axioms upper_if_cover
end Fto.Construct23Pooled
"""
def main(work,compile,stage):
    ids=[];raws={}
    for folder in bundles(stage):
        manifest=json.loads((folder/'manifest.json').read_text())
        for r,v in manifest.items():
            n=int(r);assert n not in raws
            raw=gzip.decompress((folder/f'Family{r}.lean.gz').read_bytes())
            assert sha(raw)==v['lean_sha256'];raws[n]=raw
    ids=sorted(raws)
    expected=source(ids)
    output=TOP/('PooledFamilies.lean' if stage==49 else f'PooledFamilies{stage}.lean')
    if output.exists():assert output.read_text()==expected
    else:output.write_text(expected)
    if not compile:
        print('Generated union source for',len(ids),'families');return
    work.mkdir(parents=True,exist_ok=False)
    env=os.environ.copy()
    project=subprocess.check_output(['lake','env','printenv','LEAN_PATH'],cwd=ROOT/'lean',text=True).strip()
    env['LEAN_PATH']=str(work)+os.pathsep+project
    for n in ids:
        f=work/f'Family{n}.lean';f.write_bytes(raws[n])
        p=subprocess.run(['lean','-j1','--root='+str(work),'-o',str(work/f'Family{n}.olean'),str(f)],
            cwd=ROOT/'lean',env=env,capture_output=True,text=True)
        if p.returncode:raise RuntimeError(f'Family{n}: '+p.stdout+p.stderr)
        assert 'sorry' not in p.stdout+p.stderr
        print('compiled',n,flush=True)
    f=work/output.name;f.write_text(expected)
    p=subprocess.run(['lean','-j1','--root='+str(work),str(f)],cwd=ROOT/'lean',env=env,capture_output=True,text=True)
    if p.returncode:raise RuntimeError(p.stdout+p.stderr)
    lines=(p.stdout+p.stderr).splitlines()
    assert len(lines)==2 and all('depends on axioms: [propext, Classical.choice, Quot.sound]' in l for l in lines),lines
    print('\n'.join(lines),flush=True)
    (work/'audit.json').write_text(json.dumps(dict(families=len(ids),source_sha256=sha(expected.encode()),axioms=lines),indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('work',type=Path);p.add_argument('--compile',action='store_true')
    p.add_argument('--stage',type=int,default=49)
    a=p.parse_args();main(a.work.resolve(),a.compile,a.stage)
