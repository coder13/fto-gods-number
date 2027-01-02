"""Prepare and finish a pooled-neighbor family from a materialized screen."""
import argparse,hashlib,json,shutil,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;TOP=HERE.parent;ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from run import fmt
from extend23 import check

def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return dict(l.split() for l in p.read_text().splitlines())
def prepare(n,screen):
    p=HERE/f'neighbor-wave{n}';p.mkdir(exist_ok=False)
    d=json.loads((screen/'screen.json').read_text());b=bytes.fromhex(d['best'][0]['body'])
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    matches=[i for i,r in enumerate(rows) if bytes.fromhex(r[0])==b]
    assert len(matches)==1,'This path requires an exact indexed body frame'
    for src,dst in [('best-words.tsv','transferred.tsv'),('best-missing.ids','missing.ids'),('screen.json','screen.json')]:
        shutil.copy(screen/src,p/dst)
    ids=list(map(int,(p/'missing.ids').read_text().splitlines()));corners=sorted(corner_tree())
    (p/'selection.json').write_text(json.dumps(dict(selected_body=b.hex(),index_row=matches[0],
        source_families=d['source_families'],transferred=11520-len(ids),missing=len(ids)),indent=2)+'\n')
    (p/'targets.tsv').write_text(''.join(f'{sha(corners[i]+b)}\t{(corners[i]+b).hex()}\n' for i in ids))
    print('prepared',n,'row',matches[0],'missing',len(ids),flush=True)
def solve(n,tables,max_seconds=300):
    p=HERE/f'neighbor-wave{n}';targets=read(p/'targets.tsv')
    if not (p/'prefill.tsv').exists():
        subprocess.run([sys.executable,'-B',str(HERE/'indexed_prefill.py'),str(p)],check=True)
    done=set(read(p/'prefill.tsv'));assert done<=targets.keys()
    for ms in (3000,15000,90000,300000):
        if ms>max_seconds*1000:break
        ids=targets.keys()-done
        if not ids:break
        f=p/f'direct-{ms//1000}s.tsv';assert not f.exists()
        idsfile=p/f'unknown-before-{ms//1000}s.ids';idsfile.write_text(''.join(k+'\n' for k in sorted(ids)))
        with (p/f'screen-{ms//1000}s.log').open('w') as log:
            subprocess.run([sys.executable,'-B',str(TOP/'residual23/direct.py'),str(f),
                '--tables',tables,'--targets',str(p/'targets.tsv'),'--ids',str(idsfile),'--ms',str(ms)],
                stdout=log,stderr=subprocess.STDOUT,check=True)
        done.update(read(f));print(ms,'ms:',len(done),'/',len(targets),flush=True)
    assert len(done)==len(targets),'unresolved targets remain'
def finish(n,work):
    p=HERE/f'neighbor-wave{n}';sel=json.loads((p/'selection.json').read_text())
    b=bytes.fromhex(sel['selected_body']);row=sel['index_row']
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    assert bytes.fromhex(rows[row][0])==b
    corners=sorted(corner_tree());words={}
    for i,w in read(p/'transferred.tsv').items():words[int(i)]=tuple(int(c,16) for c in w) if w!='-' else ()
    targets=read(p/'targets.tsv');missing={sha(corners[int(i)]+b):int(i) for i in (p/'missing.ids').read_text().splitlines()}
    assert targets.keys()==missing.keys()
    for f in [*([p/'prefill.tsv'] if (p/'prefill.tsv').exists() else []),*sorted(p.glob('direct-*s.tsv'))]:
        for k,w in read(f).items():
            i=missing[k];assert i not in words
            words[i]=tuple(int(c,16) for c in w)
    assert set(words)==set(range(11520))
    for i,w in words.items():
        assert len(w)<=23 and play(corners[i]+b,w) in frames
        check(corners[i]+b,w)
    raw=('FTO1 '+b.hex()+'\n'+''.join(fmt(words[i])+'\n' for i in range(11520))).encode()
    work.mkdir(parents=True,exist_ok=False);(work/(b.hex()+'.txt')).write_bytes(raw)
    known=set()
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*TOP.glob('*_hits.tsv')]:
        if f.name==f'round{n}_hits.tsv':continue
        for l in f.open():
            r,i=map(int,l.split()[:2])
            if r==row:known.add(i)
    gaps=set(map(int,rows[row][3:]));new=sorted(gaps-known)
    (TOP/f'round{n}_hits.tsv').write_text(''.join(f'{row}\t{i}\t'+''.join(format(m,'x') for m in words[i])+'\n' for i in new))
    (p/'audit.json').write_text(json.dumps(dict(row=row,ledger_sha256=sha(raw),transferred=sel['transferred'],
        direct=sel['missing'],indexed_gaps=len(gaps),new_indexed=len(new),prior_indexed=len(gaps)-len(new),
        scope='Full fixed-body ledger; indexed overlap removed. Other partial coverage may exist.'),indent=2)+'\n')
    print('verified full ledger',len(words),'new indexed',len(new))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('action',choices=['prepare','solve','finish']);a.add_argument('round',type=int)
    a.add_argument('path',type=Path,nargs='?');a.add_argument('--tables',default='/private/tmp/fto-construct23-tables')
    a.add_argument('--max-seconds',type=int,default=300)
    x=a.parse_args()
    if x.action=='prepare':prepare(x.round,x.path.resolve())
    elif x.action=='solve':solve(x.round,x.tables,x.max_seconds)
    else:finish(x.round,x.path.resolve())
