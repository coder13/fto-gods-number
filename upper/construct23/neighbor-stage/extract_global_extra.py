"""Extract the 19 already-solved partial-panel rows from pinned Global files."""
import hashlib
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
D=ROOT/'lower/h200/results/global-reverse3/dense15'
SOURCES=['repair7/added.tsv','repair4/all120.tsv']
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    panel=[bytes.fromhex(x)[24:] for x in (HERE/'input/panel.txt').read_text().splitlines()]
    old={bytes.fromhex(s):(int(i),int(k)) for i,k,s in
         (l.split() for l in (HERE/'remaining.tsv').read_text().splitlines())}
    old={s:v for s,v in old.items() if v[0] in (2,6)}
    left={bytes.fromhex(s) for h,s in (l.split() for l in (D/'repair4/left78.tsv').read_text().splitlines())
          if bytes.fromhex(s)[24:] in (panel[2],panel[6])}
    require=set(old)-left
    assert len(require)==19 and len(left)==54 and left<=set(old)
    found={}; hashes={}
    for name in SOURCES:
        raw=(D/name).read_bytes()
        hashes[name]=sha(raw)
        for l in raw.decode().splitlines():
            s,w=l.split(); s=bytes.fromhex(s)
            if s in require: found.setdefault(s,(w,name))
    assert set(found)==require
    text=''.join(f'{old[s][0]}\t{old[s][1]}\t{s.hex()}\t{found[s][0]}\n'
                 for s in sorted(found,key=old.get))
    meta=dict(source_sha256=hashes,rows=len(found),
              provenance={s.hex():found[s][1] for s in sorted(found)})
    outputs={'input/global-extra.tsv':text,
             'input/global-extra-provenance.json':json.dumps(meta,indent=2,sort_keys=True)+'\n'}
    for name,content in outputs.items():
        if '--check' in sys.argv: assert (HERE/name).read_text()==content
        else: (HERE/name).write_text(content)
if __name__=='__main__': main()
