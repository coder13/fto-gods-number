"""Audit full-state ownership and emit replayable scramble receipts."""
from collections import Counter,defaultdict
from functools import lru_cache
import argparse
import hashlib
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'upper/construct23'))
from short_receipts import play,frames
from model import undo,corner_tree
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check

def sha(s):return hashlib.sha256(s).hexdigest()
@lru_cache(None)
def body_actions(body):
    images=[(bytes(c[body[j-24]] for j in p[24:]),p,c) for p,c in ACTIONS]
    best=min(x[0] for x in images)
    return best,[(p,c) for b,p,c in images if b==best]
def canonical(s):
    b,actions=body_actions(s[24:])
    return min(transform(s,p,c) for p,c in actions)

def read_words(folder,names):
    out={}
    for name in names:
        for l in (folder/name).open():
            a,w=l.split()
            assert a not in out
            out[a]=(w,name)
    return out

def panel(folder,names):
    targets=dict(l.split() for l in (folder/'targets.tsv').open())
    words=read_words(folder,names)
    assert set(words)<=set(targets)
    scr=[];final=['id\tlength\tstage\n']; keys=set()
    for a,(w,name) in sorted(words.items()):
        s=bytes.fromhex(targets[a])
        assert len(s)==60 and sha(s)==a
        word=tuple(int(c,16) for c in w)
        assert len(word)<=23
        goal=check(s,word)
        assert play(s,word)==goal
        g=frames.index(goal);back=tuple(undo(word))
        assert play(frames[g],back)==s
        scr.append(f'{a}\t{g}\t'+''.join(format(m,'x') for m in back)+'\n')
        final.append(f'{a}\t{len(word)}\t{name}\n')
        k=canonical(s);assert k not in keys;keys.add(k)
    missing=set(targets)-set(words)
    (folder/'scrambles.tsv').write_text(''.join(scr))
    (folder/'final.tsv').write_text(''.join(final))
    (folder/'final-unsolved.tsv').write_text(''.join(f'{a}\t{targets[a]}\n' for a in sorted(missing)))
    return keys,Counter(len(w) for w,name in words.values()),len(missing)

def main():
    fresh,fl,fm=panel(HERE/'fresh',['direct-3s.tsv','direct-15s.tsv','direct-90s.tsv'])
    independent,il,im=panel(HERE/'independent',['direct-3s.tsv'])
    original,ol,om=panel(HERE,['direct-3s.tsv','direct-retry.tsv'])
    import json,gzip
    snapshot=json.loads((HERE/'local-snapshot.json').read_text())
    raw=gzip.decompress((HERE/'local-indexed.tsv.gz').read_bytes())
    assert sha(raw)==snapshot['indexed_sha256']
    prior={bytes.fromhex(l) for l in raw.decode().splitlines()}
    assert len(prior)==snapshot['indexed_full_states']
    print('fresh',len(fresh),'unknown',fm,'lengths',dict(sorted(fl.items())))
    print('independent',len(independent),'unknown',im,'lengths',dict(sorted(il.items())))
    print('full-state intersections fresh/independent',len(fresh&independent),
          'fresh/original',len(fresh&original),'independent/original',len(independent&original))
    print('explicit indexed bank intersections fresh',len(fresh&prior),
          'independent',len(independent&prior))
    raw_bundle=(HERE/'local-bundle-manifest.json').read_bytes()
    assert sha(raw_bundle)==snapshot['bundle_sha256']
    bundle=json.loads(raw_bundle)
    full_bodies={body_actions(bytes.fromhex(v['body']))[0] for v in bundle.values()}
    corners=set(sorted_corners)
    def in_bundle(s):
        return s[24:] in full_bodies and s[:24] in corners
    print('full-state bundle intersections fresh',sum(map(in_bundle,fresh)),
          'independent',sum(map(in_bundle,independent)))
    global_manifest=json.loads(gzip.decompress((HERE/'fresh/target11-manifest.json.gz').read_bytes()))
    global_keys=set(global_manifest['universe'])
    def global_key(s):
        return sha(min(transform(s,p,c) for p,c in ACTIONS))
    print('independent overlap with frozen Global universe',sum(global_key(s) in global_keys for s in independent))
    print('Scope excludes unmaterialized global methods and other workers’ ledgers.')
if __name__=='__main__':
    sorted_corners=sorted(corner_tree())
    main()
