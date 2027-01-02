"""Replay and reconcile the frozen three-turn bridge receipts."""
import argparse,gzip,hashlib,json,sys,time,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from finalize import canonical,body_actions
from extend23 import check
P=HERE/'bridge100'
EXPECTED='3766a6c647ec3828f86e608316afc3e550439b5fff35aca270aba1ad7891a22d'
def sha(x):return hashlib.sha256(x).hexdigest()
def main(source=None):
    if source:
        raw=source.read_bytes();assert sha(raw)==EXPECTED
        P.mkdir(exist_ok=False);(P/'source.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    raw=gzip.decompress((P/'source.tsv.gz').read_bytes());assert sha(raw)==EXPECTED
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    corners=sorted(corner_tree())
    known=set();keys=set()
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*TOP.glob('*_hits.tsv')]:
        m=re.fullmatch(r'round(\d+)_hits.tsv',f.name)
        if m and int(m[1])>=100:continue
        for line in f.read_text().splitlines():
            r,i=map(int,line.split()[:2]);known.add((r,i))
    for r,i in sorted(known):
        keys.add(canonical(corners[i]+bytes.fromhex(rows[r][0])))
    complete=set()
    for f in (ROOT/'lower/h200/results/global-return-completed.tsv',ROOT/'lower/h200/results/family-wave/seams-additional.txt'):
        complete.update(body_actions(bytes.fromhex(l.split()[0]))[0] for l in f.read_text().splitlines())
    for f in [TOP/'residual23/local-bundle-manifest.json',HERE/'waves-family-bundle/manifest.json',HERE/'waves-family-bundle63/manifest.json',*HERE.glob('near-wave*/bundle/manifest.json'),*HERE.glob('neighbor-wave*/bundle/manifest.json')]:
        
        m=re.search(r'(?:near|neighbor)-wave(\d+)',str(f))
        if m and int(m[1])>=100:continue
        complete.update(body_actions(bytes.fromhex(v['body']))[0] for v in json.loads(f.read_text()).values())
    accepted=[];seen=set();skipped={}
    for line in raw.decode().splitlines():
        r,i,w=line.split();r,i=int(r),int(i)
        assert str(i) in rows[r][3:]
        b=bytes.fromhex(rows[r][0]);s=corners[i]+b;v=tuple(int(c,16) for c in w)
        assert len(v)<=23 and play(s,v) in frames;check(s,v)
        k=canonical(s)
        reason=('indexed' if (r,i) in known else 'complete_body' if body_actions(b)[0] in complete
                else 'canonical' if k in keys or k in seen else None)
        if reason:skipped[reason]=skipped.get(reason,0)+1;continue
        seen.add(k);accepted.append((r,i,w))
    assert len(accepted)+sum(skipped.values())==1175
    text=''.join(f'{r}\t{i}\t{w}\n' for r,i,w in sorted(accepted))
    out=TOP/'round100_hits.tsv'
    if out.exists():assert out.read_text()==text
    else:out.write_text(text)
    report=dict(source_sha256=EXPECTED,input=1175,accepted=len(seen),skipped=skipped,
      scope='Dual replay and full-state canonical comparison to indexed and complete pinned local inventories. Other live methods may overlap.')
    (P/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--freeze',type=Path);main(p.parse_args().freeze)
