"""Import only independently replayed, genuinely new neighbor-audit receipts."""
import argparse,gzip,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;TOP=HERE.parent;ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from finalize import canonical,body_actions
from extend23 import check
P=HERE/'neighbor-audit97'
def sha(b):return hashlib.sha256(b).hexdigest()
def freeze(source):
    raw=source.read_bytes();d=json.loads(raw);P.mkdir(exist_ok=False)
    hits=[x for x in d if x['length']<=23]
    assert len(hits)==5
    (P/'source.json').write_text(json.dumps(dict(source_sha256=sha(raw),hits=hits),indent=2)+'\n')
def integrate():
    d=json.loads((P/'source.json').read_text());rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    corners=sorted(corner_tree());known=set()
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*TOP.glob('*_hits.tsv')]:
        if f.name=='round97_hits.tsv':continue
        known.update(tuple(map(int,l.split()[:2])) for l in f.open())
    complete=set()
    for f in (ROOT/'lower/h200/results/global-return-completed.tsv',ROOT/'lower/h200/results/family-wave/seams-additional.txt'):
        complete.update(body_actions(bytes.fromhex(l.split()[0]))[0] for l in f.read_text().splitlines())
    for f in (TOP/'residual23/local-bundle-manifest.json',HERE/'waves-family-bundle/manifest.json',HERE/'waves-family-bundle63/manifest.json',*HERE.glob('near-wave*/bundle/manifest.json'),*HERE.glob('neighbor-wave*/bundle/manifest.json')):
        complete.update(body_actions(bytes.fromhex(x['body']))[0] for x in json.loads(f.read_text()).values())
    residual=TOP/'residual23'
    local={bytes.fromhex(l) for l in gzip.decompress((residual/'local-indexed.tsv.gz').read_bytes()).decode().splitlines()}
    panels={canonical(bytes.fromhex(l.split()[1])) for n in ('targets.tsv','fresh/targets.tsv','independent/targets.tsv')
            for l in (residual/n).read_text().splitlines()}
    glob=set(json.loads(gzip.decompress((residual/'fresh/target11-manifest.json.gz').read_bytes()))['universe'])
    accepted={};skipped={};keys=set()
    for x in d['hits']:
        r,i=x['row'],x['corner'];b=bytes.fromhex(rows[r][0]);s=corners[i]+b
        w=tuple(int(c,16) for c in x['word'])
        assert len(w)==x['length']<=23 and play(s,w) in frames
        check(s,w);k=canonical(s)
        if 'canonical_sha256' in x:assert hashlib.sha256(k).hexdigest()==x['canonical_sha256']
        assert i in map(int,rows[r][3:])
        reason=('indexed' if (r,i) in known else 'complete_body' if body_actions(b)[0] in complete
            else 'local' if k in local else 'panel' if k in panels else 'global' if sha(k) in glob
            else 'duplicate' if k in keys else None)
        if reason:skipped[reason]=skipped.get(reason,0)+1;continue
        keys.add(k);accepted[r,i]=x['word']
    text=''.join(f'{r}\t{i}\t{w}\n' for (r,i),w in sorted(accepted.items()))
    (TOP/'round97_hits.tsv').write_text(text)
    result=dict(input=len(d['hits']),accepted=len(keys),skipped=skipped,
        scope='All supplied short words dual-replayed; comparison to pinned inventories and current indexed waves. Live external coverage excluded.')
    (P/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--freeze',type=Path);a=p.parse_args()
    if a.freeze:freeze(a.freeze)
    integrate()
