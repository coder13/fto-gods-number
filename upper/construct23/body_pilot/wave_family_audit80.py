"""Count distinct certified body orbits and their stabilizers against pinned inventories."""
import gzip,hashlib,json,sys
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent;TOP=HERE.parent;ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from finalize import body_actions
from neighbor_seeds import ACTIONS
from model import corner_tree
from extend_gaps import transform

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=HERE/'neighbor-wave80/bundle';manifest=json.loads((p/'manifest.json').read_text())
    prior=set()
    for f in (ROOT/'lower/h200/results/global-return-completed.tsv',ROOT/'lower/h200/results/family-wave/seams-additional.txt'):
        prior.update(body_actions(bytes.fromhex(l.split()[0]))[0] for l in f.read_text().splitlines())
    local=json.loads((TOP/'residual23/local-bundle-manifest.json').read_text())
    prior.update(body_actions(bytes.fromhex(v['body']))[0] for v in local.values())
    earlier=json.loads((HERE/'waves-family-bundle/manifest.json').read_text())
    prior.update(body_actions(bytes.fromhex(v['body']))[0] for v in earlier.values())
    earlier63=json.loads((HERE/'waves-family-bundle63/manifest.json').read_text())
    prior.update(body_actions(bytes.fromhex(v['body']))[0] for v in earlier63.values())
    earlier67=json.loads((HERE/'near-wave67/bundle/manifest.json').read_text())
    prior.update(body_actions(bytes.fromhex(v['body']))[0] for v in earlier67.values())
    earlier75=json.loads((HERE/'neighbor-wave75/bundle/manifest.json').read_text())
    prior.update(body_actions(bytes.fromhex(v['body']))[0] for v in earlier75.values())
    corners=sorted(corner_tree());seen=set();details=[];mass=0;orbits=0
    for r,rec in sorted(manifest.items(),key=lambda x:int(x[0])):
        b=bytes.fromhex(rec['body']);k=body_actions(b)[0]
        assert k not in prior and k not in seen;seen.add(k)
        raw=gzip.decompress((p/f'{r}.txt.gz').read_bytes())
        lean=gzip.decompress((p/f'Family{r}.lean.gz').read_bytes())
        assert sha(raw)==rec['ledger_sha256'] and sha(lean)==rec['lean_sha256']
        lines=raw.decode().splitlines();assert lines[0]=='FTO1 '+b.hex() and len(lines)==11521
        assert rec['rows']==11520 and rec['max_length']<=23
        images={bytes(c[b[j-24]] for j in q[24:]) for q,c in ACTIONS}
        stab=[(q,c) for q,c in ACTIONS if bytes(c[b[j-24]] for j in q[24:])==b]
        assert len(images)*len(stab)==len(ACTIONS)
        # Burnside counts corner orbits in the fixed body under its stabilizer.
        fixed=[sum(transform(corner+b,q,c)[:24]==corner for corner in corners) for q,c in stab]
        assert sum(fixed)%len(stab)==0
        n=sum(fixed)//len(stab);m=len(images)*len(corners)
        orbits+=n;mass+=m
        details.append(dict(row=int(r),body_images=len(images),stabilizer=len(stab),full_state_orbits=n,raw_framed_states=m))
    out=dict(bodies=len(seen),prior_body_overlap=0,fixed_body_rows=len(seen)*len(corners),
        full_state_orbits=orbits,raw_framed_states=mass,details=details,
        scope='Full-family Lean certificates; counts relative to pinned complete-body inventories only. Other partial coverage may overlap. Raw framed states include all body images in the project action.')
    (HERE/'wave-family-audit80.json').write_text(json.dumps(out,indent=2)+'\n')
    print({k:v for k,v in out.items() if k!='details'})
if __name__=='__main__':main()
