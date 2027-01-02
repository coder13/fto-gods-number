"""Audit all pooled family certificates, accounting for nonfree symmetries."""
import gzip,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;TOP=HERE.parent;ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from wave_neighbor_cover import bundles
from finalize import body_actions
from neighbor_seeds import ACTIONS
from model import corner_tree
from extend_gaps import transform

def sha(b):return hashlib.sha256(b).hexdigest()
def main(stage=49):
    prior=set()
    for f in (ROOT/'lower/h200/results/global-return-completed.tsv',
              ROOT/'lower/h200/results/family-wave/seams-additional.txt'):
        prior.update(body_actions(bytes.fromhex(l.split()[0]))[0] for l in f.read_text().splitlines())
    prior.update(body_actions(bytes.fromhex(v['body']))[0] for v in json.loads((TOP/'residual23/local-bundle-manifest.json').read_text()).values())
    corners=sorted(corner_tree());seen=set();details=[]
    for folder in bundles(stage):
        for r,rec in json.loads((folder/'manifest.json').read_text()).items():
            b=bytes.fromhex(rec['body']);k=body_actions(b)[0]
            assert k not in prior and k not in seen;seen.add(k)
            raw=gzip.decompress((folder/f'{r}.txt.gz').read_bytes())
            lean=gzip.decompress((folder/f'Family{r}.lean.gz').read_bytes())
            assert sha(raw)==rec['ledger_sha256'] and sha(lean)==rec['lean_sha256']
            lines=raw.decode().splitlines()
            assert lines[0]=='FTO1 '+b.hex() and len(lines)==11521
            assert rec['rows']==11520 and rec['max_length']<=23
            images={bytes(c[b[j-24]] for j in p[24:]) for p,c in ACTIONS}
            stab=[(p,c) for p,c in ACTIONS if bytes(c[b[j-24]] for j in p[24:])==b]
            assert len(images)*len(stab)==len(ACTIONS)
            fixed=sum(sum(transform(v+b,p,c)[:24]==v for v in corners) for p,c in stab)
            assert fixed%len(stab)==0
            details.append(dict(row=int(r),bundle=str(folder.relative_to(HERE)),stabilizer=len(stab),
                full_state_orbits=fixed//len(stab),raw_framed_states=len(images)*len(corners)))
    out=dict(bodies=len(seen),fixed_body_rows=len(seen)*len(corners),
        full_state_orbits=sum(d['full_state_orbits'] for d in details),
        raw_framed_states=sum(d['raw_framed_states'] for d in details),details=details,
        scope='Distinct from pinned completed-body inventories and local bundle. Other partial coverage may overlap. Hash audit assumes the recorded Lean checks.')
    (HERE/('pooled-family-inventory.json' if stage==49 else f'pooled-family-inventory{stage}.json')).write_text(json.dumps(out,indent=2)+'\n')
    print({k:v for k,v in out.items() if k!='details'})
if __name__=='__main__':main(int(sys.argv[1]) if len(sys.argv)>1 else 49)
