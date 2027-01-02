"""Replay neighbour ledgers and count disjoint symmetry-expanded bodies."""
import argparse
import json
from pathlib import Path

from coverage_probe import selected_bodies
from ledger import verify
from model import group_actions, solved, step


def audit(folder):
    _, selected = selected_bodies()
    actions = group_actions()

    def orbit(body):
        return {step(c,step(solved[:24]+body,p))[24:] for p,c in actions}

    seen = {min(orbit(b)) for b in selected}
    rows = []
    images = 0
    for path in sorted(folder.glob('*.txt.gz')):
        record = verify(-1,path.read_bytes())
        _, key, raw, count, longest, at23, sha = record
        imageset = orbit(bytes.fromhex(raw))
        canonical = min(imageset)
        if canonical in seen:
            raise ValueError('duplicate or previously selected body')
        seen.add(canonical)
        images += len(imageset)
        rows.append(dict(file=path.name,orbit_sha256=key,body=raw,
                         positions=count,max_word=longest,words_23=at23,
                         sha256=sha,body_images=len(imageset)))
    if not rows:
        raise ValueError('no certificates')
    return dict(certificates=rows,new_canonical_bodies=len(rows),
                new_oriented_bodies=images,new_positions_mod_rotations=images*960)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    result=audit(a.folder)
    manifest=a.folder/'manifest.json'
    if a.write:
        with manifest.open('x') as f:
            json.dump(result,f,indent=2)
            f.write('\n')
    elif json.loads(manifest.read_text()) != result:
        raise ValueError('manifest mismatch')
    print({k:v for k,v in result.items() if k!='certificates'},flush=True)


if __name__=='__main__':
    main()
