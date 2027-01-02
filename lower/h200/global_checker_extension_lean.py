"""Pack source slack bounds and audit short-extension provenance.

The Lean theorem transports any source bound. The manifest connects exported
native states to packed source lanes; this external linkage is not a kernel
proof of literal target membership.
"""
import argparse
from contextlib import redirect_stdout
from io import StringIO
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

from extend23 import check
from model import frames, play, require, undo

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'lower/h200/results/global-checker-target-ownership-v1/body6576-splice-union'
EXT = ROOT / 'lower/h200/results/family-wave/scramble-extend-v1'

def digest(b):
    return sha256(b).hexdigest()

def sources():
    report=json.loads((BASE/'report.json').read_text())
    raw=gzip.decompress((BASE/'witnesses.tsv.gz').read_bytes())
    require(digest(raw)==report['union_sha256'],'source digest')
    by_length={}
    for line in raw.decode().splitlines():
        key,state,word=line.split('\t')
        s=bytes.fromhex(state); w=tuple(int(c,16) for c in word)
        require(digest(s)==key,'source key')
        goal=check(s,w)
        by_length.setdefault(len(w),[]).append((key,s,w,frames.index(goal)))
    require(sum(map(len,by_length.values()))==2261,'source count')
    return by_length

def generate(out):
    require(not out.exists(),'fresh output')
    groups=sources()
    sys.path.insert(0,str(ROOT/'upper'))
    from sliced import batch
    stream=StringIO(); lanes=[]; index={}
    with redirect_stdout(stream):
        print('''import Fto.Sliced
import Fto.Lower.TargetSlackSym
namespace Fto.Sliced.Body6576Slack
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192''')
        number=0
        for n,rows in sorted(groups.items()):
            rows.sort()
            for offset in range(0,len(rows),16):
                name=f'batch{number}'
                chunk=rows[offset:offset+16]
                batch([(int.from_bytes(s,'little'),w,r) for _,s,w,r in chunk],name)
                print(f'''theorem bound{number} (i : Fin {name}.count) :
    within (lane {name}.start i.val) {n} := by
  have h := {name}Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact replayBound {name} h.2 i''')
                for lane,(key,s,w,r) in enumerate(chunk):
                    lanes.append(f'{key}\t{number}\t{lane}\t{n}\n')
                    index[(s.hex(),''.join(format(m,'x') for m in w))]=(number,lane,n)
                number+=1
        print('end Fto.Sliced.Body6576Slack')
        print('#print axioms Fto.Lower.TargetSlack.ballSym')
    raw=gzip.decompress((EXT/'witnesses.tsv.gz').read_bytes())
    report=json.loads((EXT/'report.json').read_text())
    require(digest(raw)==report['witnesses_sha256'],'extension digest')
    used=set(); targets=[]
    for line in raw.decode().splitlines():
        key,x,w,s,sw,u=line.split('\t')
        require((s,sw) in index,'exact source lane')
        batch_id,lane,n=index[(s,sw)]
        ext=tuple(int(c,16) for c in u)
        require(len(ext) in (1,2) and n+len(ext)<=23,'budget')
        require(play(bytes.fromhex(s),ext).hex()==x,'extension state')
        require(''.join(format(m,'x') for m in undo(ext))+sw==w,'extension solution')
        check(bytes.fromhex(x),tuple(int(c,16) for c in w))
        require(key not in used,'duplicate exported key')
        used.add(key)
        targets.append(f'{key}\t{batch_id}\t{lane}\t{n}\t{u}\n')
    require(len(used)==59696,'target count')
    out.mkdir(parents=True)
    (out/'Body6576Slack.lean').write_text(stream.getvalue())
    files={}
    for name,rows in [('lanes.tsv.gz',lanes),('targets.tsv.gz',targets)]:
        b=''.join(rows).encode()
        (out/name).write_bytes(gzip.compress(b,mtime=0))
        files[name]=digest(b)
    result=dict(source_sha256=digest(gzip.decompress((BASE/'witnesses.tsv.gz').read_bytes())),
        extension_sha256=digest(raw),source_lanes=len(index),target_rows=len(used),
        lean_sha256=digest(stream.getvalue().encode()),files=files,
        scope='Lean proves each packed source bound and generic ballSym. Python checks raw extension provenance. Canonical key and target membership remain external.')
    (out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    generate(p.parse_args().output)
