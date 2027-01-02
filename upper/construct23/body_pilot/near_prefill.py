"""Find charged short entrances from frozen indexed targets into certified bodies."""
import gzip,hashlib,json,sys,time,re
from functools import lru_cache
from pathlib import Path
from collections import defaultdict
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import identity,moves,step,play,frames,corner_tree
from neighbor_seeds import ACTIONS
from neighbor_transfer import ball,body_image
from extend_gaps import transform
from extend23 import check
from wave_neighbor_cover import bundles

def sha(x):return hashlib.sha256(x).hexdigest()
@lru_cache(None)
def maps(p,c):
    ip=bytes(p.index(j) for j in identity)
    ic=bytes(c.index(j) for j in identity)
    rename=tuple(moves.index(step(ip,step(m,p))) for m in moves)
    return ip,ic,rename

def combine(q,w,paths,commuting=False,windows=False):
    v=q+w
    if len(v)>23:
        v=None
        for k in range(min(4,len(w))+1):
            u=paths.get(play(identity,q+w[:k]))
            if u is not None and len(u)+len(w)-k<=23:
                v=u+w[k:];break
    if commuting:
        from commuting_finish import reduce_prefix
        reduced=reduce_prefix(q,w)
        if len(reduced)<=23 and (v is None or (len(reduced),reduced)<(len(v),v)):
            assert play(identity,q+w)==play(identity,reduced)
            v=reduced
    if windows and v is None:
        # Replace any suffix of the entrance plus a prefix of the solution.
        # The retained entrance prefix is charged in the final word.
        for j in range(len(q)):
            state=play(identity,q[j:])
            for k in range(1,min(len(w),8-len(q)+j)+1):
                state=step(state,moves[w[k-1]])
                u=paths.get(state)
                if u is None:continue
                candidate=q[:j]+u+w[k:]
                if len(candidate)<=23 and (v is None or (len(candidate),candidate)<(len(v),v)):
                    assert play(identity,q+w)==play(identity,candidate)
                    v=candidate
    return v if v is not None and len(v)<=23 else None


def main(folder,stage,indexed=False,depth=2,commuting=False,windows=False):
    tick=time.monotonic()
    plan=json.loads((folder/'plan.json').read_text())
    assert sha((folder/'targets.tsv').read_bytes())==plan['targets_sha256']
    targets=dict(l.split() for l in (folder/'targets.tsv').read_text().splitlines())
    index=defaultdict(list);sources={};corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    folders=list(bundles(stage))
    for f in folders:
        for r,rec in json.loads((f/'manifest.json').read_text()).items():
            b=bytes.fromhex(rec['body']);sources[r]=(f,rec)
            for p,c in ACTIONS:index[body_image(b,p,c)].append((r,p,c))
    indexed_lookup=defaultdict(list); indexed_words={}
    if indexed:
        rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
        known=defaultdict(dict)
        for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*sorted(TOP.glob('*_hits.tsv'))]:
            m=re.fullmatch(r'round(\d+)_hits.tsv',f.name)
            if m and int(m[1])>=plan['round']:continue
            for line in f.read_text().splitlines():
                r,i,w=line.split();known[int(r)][int(i)]=tuple(int(c,16) for c in w) if w!='-' else ()
        for r,entries in known.items():
            b=bytes.fromhex(rows[r][0]); lookup={}
            for p,c in ACTIONS:
                if body_image(b,p,c)!=b:continue
                ip,ic,rename=maps(p,c)
                for i,w in entries.items():
                    z=transform(corners[i]+b,p,c)
                    v=tuple(rename[m] for m in w)
                    if z[:24] not in lookup or len(v)<len(lookup[z[:24]]):lookup[z[:24]]=v
            indexed_words[r]=(b,lookup)
            for p,c in ACTIONS:indexed_lookup[body_image(b,p,c)].append((r,p,c))
    paths=ball(4)
    assert 1<=depth<=5
    qs=[()]
    layer=[()]
    for _ in range(depth):
        layer=[q+(m,) for q in layer for m in range(16) if not q or q[-1]%8!=m%8]
        qs.extend(layer)
    @lru_cache(None)
    def words(r):
        f,rec=sources[r];raw=gzip.decompress((f/f'{r}.txt.gz').read_bytes())
        assert sha(raw)==rec['ledger_sha256']
        lines=raw.decode().splitlines()
        assert lines[0]=='FTO1 '+rec['body'] and len(lines)==11521
        return [tuple(int(c,16) for c in w) if w!='-' else () for w in lines[1:]]
    @lru_cache(None)
    def routes(body):
        result=[]
        for q in qs:
            b=play(bytes(24)+body,q)[24:]
            if b in indexed_lookup or b in index:result.append(q)
        return result
    found={};provenance={};probes=0
    for key,raw in targets.items():
        s=bytes.fromhex(raw);assert sha(s)==key
        best=None
        for q in routes(s[24:]):
            t=play(s,q);probes+=1
            for r,p,c in indexed_lookup.get(t[24:],()):
                ip,ic,rename=maps(p,c)
                z=transform(t,ip,ic)
                w=indexed_words[r][1].get(z[:24])
                if w is None:continue
                w=tuple(rename[m] for m in w)
                v=combine(q,w,paths,commuting,windows)
                if v is None:continue
                if best is None or (len(v),v)<(len(best[0]),best[0]):best=(v,'indexed:'+str(r),-1,q)
            for r,p,c in index.get(t[24:],()):
                ip,ic,rename=maps(p,c)
                z=transform(t,ip,ic)
                assert z[24:]==bytes.fromhex(sources[r][1]['body'])
                i=ci.get(z[:24])
                if i is None:continue
                w=tuple(rename[m] for m in words(r)[i])
                v=combine(q,w,paths,commuting,windows)
                if v is None:continue
                if best is None or (len(v),v)<(len(best[0]),best[0]):best=(v,r,i,q)
        if best:
            v,r,i,q=best
            assert play(s,v) in frames
            check(s,v)
            found[key]=''.join(format(m,'x') for m in v) or '-'
            provenance[key]=dict(row=r,corner=i,entrance=list(q))
    (folder/('prefill-indexed.tsv' if indexed else 'prefill.tsv')).write_text(''.join(f'{k}\t{v}\n' for k,v in sorted(found.items())))
    (folder/('prefill-indexed-provenance.json' if indexed else 'prefill-provenance.json')).write_text(json.dumps(provenance,indent=2)+'\n')
    print(dict(targets=len(targets),found=len(found),probes=probes,seconds=round(time.monotonic()-tick,3)),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),int(sys.argv[2]),'--indexed' in sys.argv, int(sys.argv[sys.argv.index('--depth')+1]) if '--depth' in sys.argv else 2,'--commuting' in sys.argv,'--windows' in sys.argv)
