"""Compile the archived Lean sources without regenerating the certificates."""
import argparse,gzip,hashlib,json,os,subprocess,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def main(folder,out):
    manifest=json.loads((folder/'lean/manifest.json').read_text())
    out.mkdir(parents=True,exist_ok=False)
    names=['BodyPilot6576Base']+[f'BodyPilot6576Part{i}' for i in range(5)]+['BodyPilot6576']
    assert set(names)==set(manifest)
    for name in names:
        raw=gzip.decompress((folder/'lean'/(name+'.lean.gz')).read_bytes())
        assert hashlib.sha256(raw).hexdigest()==manifest[name]
        (out/(name+'.lean')).write_bytes(raw)
    cwd=ROOT/'lean'
    project_path=subprocess.check_output(['lake','env','printenv','LEAN_PATH'],cwd=cwd,text=True).strip()
    path=str(out.resolve())+os.pathsep+project_path
    timings={}
    for name in names:
        tick=time.monotonic()
        p=subprocess.run(['lake','env','env','LEAN_PATH='+path,'lean','-j1',
            '--root='+str(out.resolve()),'-o',str(out/(name+'.olean')),str(out/(name+'.lean'))],
            cwd=cwd,text=True,capture_output=True)
        assert p.returncode==0,(name,p.stdout,p.stderr)
        if name=='BodyPilot6576':
            assert ' '.join((p.stdout+p.stderr).split())=="'Fto.Examples.BodyPilot6576.orbitCovered' depends on axioms: [propext, Classical.choice, Quot.sound]"
        else: assert not p.stderr and 'sorry' not in p.stdout
        timings[name]=round(time.monotonic()-tick,3)
    print(json.dumps(dict(verified=True,seconds=timings),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();main(a.folder.resolve(),a.out.resolve())
