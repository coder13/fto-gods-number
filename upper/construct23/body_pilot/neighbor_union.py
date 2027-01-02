"""Reconcile the four selected neighboring-body banks in full-state space."""
from pathlib import Path
import gzip,hashlib,json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'residual23'),str(HERE.parent),str(ROOT/'lower/h200')]
from finalize import canonical,body_actions
from prepare import table

def main():
    folders=[HERE/'neighbor6576-prefix5']+[HERE/f'neighbor-rank{i}' for i in (1,2,3)]
    source=body_actions(table('bodies.tsv')[6576])[0]
    bundle=json.loads((HERE.parent/'residual23/local-bundle-manifest.json').read_text())
    prior_bodies={body_actions(bytes.fromhex(v['body']))[0] for v in bundle.values()}
    bodies={source};seen=set();rows=[]
    for p in folders:
        b=bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body'])
        key=body_actions(b)[0]
        assert key not in bodies and key not in prior_bodies;bodies.add(key)
        targets={bytes.fromhex(v) for _,v in (l.split() for l in (p/'targets.tsv').read_text().splitlines())}
        keys={canonical(s) for s in targets}
        assert len(keys)==len(targets) and not keys&seen
        seen.update(keys)
        audit=json.loads((p/'audit.json').read_text())
        assert audit['lean_compiled'] and audit['distinct_full_state_orbits']==len(keys)
        manifest=json.loads((p/'lean/manifest.json').read_text())
        for n,h in manifest.items():
            assert hashlib.sha256(gzip.decompress((p/'lean'/(n+'.lean.gz')).read_bytes())).hexdigest()==h
        rows.append(dict(folder=p.name,states=len(keys),frozen_global=audit['overlap_frozen_global'],
                         frozen_index=audit['overlap_frozen_index'],frozen_panels=audit['overlap_frozen_panels']))
    print(json.dumps(dict(distinct_neighbor_bodies=len(bodies)-1,neighbor_union=len(seen),
        source_body=11520,total_with_source=len(seen)+11520,neighbors=rows,
        scope='Full-state canonical union of the four selected neighbors; frozen inventory overlap only.'),indent=2))
if __name__=='__main__':main()
