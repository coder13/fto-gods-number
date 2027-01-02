"""Bounded 10-turn edge entrance plus 13-turn full-state tail pilot."""
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import solved,moves,identity,step,play,frames
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check
import importlib.util
spec=importlib.util.spec_from_file_location('fto_native_stickers',TOP/'singletons.py')
native_stickers=importlib.util.module_from_spec(spec);spec.loader.exec_module(native_stickers)
stickers,normalize=native_stickers.stickers,native_stickers.normalize
from convert import move
EDGES=['018945ba2376','0198465b32a7','0231784b956a']

def sha(b):return hashlib.sha256(b).hexdigest()
def runs(w):
    sides=[int(m%8 in (3,4,6,7)) for m in w]
    return sum(i==0 or sides[i]!=sides[i-1] for i in range(len(sides)))
def main(out,ms,tables):
    tick=time.monotonic()
    out.mkdir(parents=True,exist_ok=False)
    bank=[[] for _ in EDGES]
    for l in (HERE/'edge-bank.tsv').read_text().splitlines():
        i,w=l.split();bank[int(i)].append(tuple(int(c,16) for c in w))
    chosen=[]
    for ws in bank:
        eligible=[w for w in ws if runs(w)>=7]
        chosen.append([eligible[(len(eligible)-1)*j//3] for j in range(4)])
    panel=json.loads((HERE/'panel-v1/panel.json').read_text())['records']
    proc=subprocess.Popen([str(ROOT/'upper/target/release/edge-tail'),str(tables),'2',str(ms)],
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    assert proc.stdout.readline().strip()=='ready'
    records=[];normal=search=0
    try:
        for item in panel:
            s=bytes.fromhex(item['state']);i=EDGES.index(item['edge_class'])
            edge=bytes(24+int(c,16) for c in EDGES[i])
            matches=[(p,c) for p,c in ACTIONS if transform(s,p,c)[24:36]==edge]
            assert matches
            p,c=matches[0];t=transform(s,p,c)
            ip=bytes(p.index(j) for j in identity)
            rename=tuple(moves.index(step(ip,step(m,p))) for m in moves)
            unrename=tuple(rename.index(j) for j in range(16))
            attempts=[]
            for prefix in chosen[i]:
                y=play(t,prefix)
                assert any(y[24:36]==f[24:36] for f in frames)
                t0=time.monotonic();raw,back=normalize(stickers(y));normal+=time.monotonic()-t0
                t0=time.monotonic();proc.stdin.write(raw+'\n');proc.stdin.flush()
                echo,word=proc.stdout.readline().rstrip('\n').split('\t');search+=time.monotonic()-t0
                assert echo==raw
                if not word:
                    attempts.append(dict(prefix=''.join(format(m,'x') for m in prefix),found=False));continue
                tail=tuple(move(back[m]) for m in word.split())
                assert len(tail)<=13 and play(y,tail) in frames
                v=tuple(unrename[m] for m in prefix+tail)
                assert len(v)<=23 and runs(v)>=7 and play(s,v) in frames
                check(s,v)
                attempts.append(dict(prefix=''.join(format(m,'x') for m in prefix),found=True))
                records.append(dict(id=item['id'],edge_class=EDGES[i],word=''.join(format(m,'x') for m in v),
                                    length=len(v),runs=runs(v),attempts=attempts))
                break
            else:records.append(dict(id=item['id'],edge_class=EDGES[i],word=None,attempts=attempts))
    finally:
        proc.stdin.close();assert proc.wait()==0
    result=dict(panel=sha((HERE/'panel-v1/panel.json').read_bytes()),bank=sha((HERE/'edge-bank.tsv').read_bytes()),
        budget_ms=ms,paths_per_target=4,targets=len(panel),solved=sum(r['word'] is not None for r in records),
        normalization_seconds=normal,solver_seconds=search,wall_seconds=time.monotonic()-tick,
        records=records,scope='Positive-only edge-first search. Four preselected paths per target. Misses do not exclude 23.')
    (out/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='records'})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--ms',type=int,default=1000)
    p.add_argument('--tables',type=Path,default=Path('/private/tmp/fto-construct23-tables'))
    a=p.parse_args();main(a.output.resolve(),a.ms,a.tables.resolve())
