"""Convert positive full-state row-658 solutions to indexed Lean receipts."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from extend23 import check

def main():
    folder=HERE/'row658'
    manifest=json.loads((folder/'manifest.json').read_text())
    raw=(folder/'targets.tsv').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==manifest['targets_sha256']
    targets=dict(l.split() for l in raw.decode().splitlines())
    body=bytes.fromhex(manifest['body']); corners=sorted(corner_tree())
    lookup={hashlib.sha256(corners[i]+body).hexdigest():i for i in manifest['pending']}
    assert targets.keys()==lookup.keys()
    words={}
    for name in ('direct-3s.tsv','direct-15s.tsv','direct-90s.tsv','direct-300s.tsv'):
        path=folder/name
        if not path.exists():continue
        for l in path.read_text().splitlines():
            k,w=l.split(); assert k in lookup and k not in words
            s=bytes.fromhex(targets[k]); assert s==corners[lookup[k]]+body
            v=tuple(int(x,16) for x in w)
            assert len(v)<=23 and play(s,v) in frames
            check(s,v)
            words[k]=w
    missing=sorted(lookup[k] for k in lookup.keys()-words.keys())
    (folder/'remaining.json').write_text(json.dumps(missing)+'\n')
    if missing:
        print('verified',len(words),'unresolved',len(missing));return
    out=HERE.parent/'round52_hits.tsv'
    out.write_text(''.join(f"658\t{lookup[k]}\t{words[k]}\n" for k in sorted(words,key=lookup.get)))
    print('verified',len(words),'new indexed entries; row 658 has all 67')
if __name__=='__main__':main()
