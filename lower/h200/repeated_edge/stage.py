"""Prepare bounded matched scanner inputs from frozen pairs and archived tokens."""
import argparse, hashlib, json, shutil, struct, time
from pathlib import Path
import producer as R

def prepare(pair, dest, source, limit=0, source_hashes=None):
    start=time.perf_counter()
    edge,jobs,sides,key=R.PAIRS[pair]
    seed=20261231+pair
    bs=R.bodies(bytes.fromhex(key),seed)
    details=[R.setup_job(j,bs) for j in jobs]
    dest.mkdir(parents=True,exist_ok=False)
    data=bytearray(b''.join(R.moves+R.frames)+b''.join(R.END.core))
    for a,h,targets,rows,q,tind in details:
        data+=bytes([a])+R.END.trit[tind]+q+b''.join(rows)
    (dest/'input.bin').write_bytes(data)
    hashes=[]
    for j,(idx,_,_) in enumerate(jobs):
        path=source/f'g{idx}.right'
        digest=R.sha(path)
        expected=source_hashes[str(idx)] if source_hashes is not None else R.BY_ID[idx]['raw']
        if digest!=expected:
            raise ValueError(f'source {idx}: actual SHA256 {digest}, expected {expected}')
        hashes.append(digest)
        out=dest/f'bank{j}.tokens'
        if limit:
            with path.open('rb') as f: out.write_bytes(f.read(limit*8))
        else:
            out.symlink_to(path.resolve())
    result=dict(pair=pair,edge=edge,jobs=jobs,sides=sides,seed=seed,
                limit_tokens=limit,source_sha256=hashes,seconds=time.perf_counter()-start)
    (dest/'stage.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('pair',type=int);p.add_argument('destination',type=Path)
    p.add_argument('--source',type=Path,default=R.SRC);p.add_argument('--limit',type=int,default=0)
    a=p.parse_args();print(json.dumps(prepare(a.pair,a.destination.resolve(),a.source.resolve(),a.limit)))
