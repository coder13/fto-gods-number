"""Validate bounded line candidates. Completeness requires the native PDB."""
import json,sys,hashlib,subprocess
from pathlib import Path
from model import frames,moves,allow,group_actions,corner_tree,play,step,solved
from extend23 import check,rename
from time import perf_counter
from collections import Counter
bundle,exe=map(Path,sys.argv[1:])
assert __debug__ and sys.byteorder=='little'
manifest=json.loads((bundle/'manifest.json').read_text())
assert manifest==json.loads(Path("results/global-checker-line-pdb.json").read_text())
for name,h in manifest['sha256'].items():
    assert hashlib.sha256((bundle/name).read_bytes()).hexdigest()==h
a=tuple(manifest['sites']);b=tuple(i for i in range(36,60) if i not in a)
assert a==(*range(36,45),51,52,53)
assert all({p[i] for i in a}==set(a) and {p[i] for i in b}==set(b) for p in moves)
exchange=0
for p,c in group_actions():
    if {p[i] for i in a}!=set(b):continue
    turn=rename(p,range(16))
    assert {p[i] for i in b}==set(a) and {p[i] for i in range(24,36)}==set(range(24,36))
    assert all(step(c,step(f,p)) in frames for f in frames)
    assert all(step(moves[i],p)==step(p,moves[turn[i]]) for i in range(16))
    exchange+=1
assert exchange==288
start=perf_counter()
r=subprocess.run([str(exe.resolve()),str(bundle),'13','2'],input=b''.join(moves)+b''.join(frames)+allow,capture_output=True,check=True)
search=perf_counter()-start
cs=set(corner_tree())
probes=[];lists=[];hist=[Counter(),Counter()]
for l in r.stdout.decode().splitlines():
    k,w=l.split()
    if len(k)==1:
        i=int(k);assert i==len(lists)
        probe=bytes.fromhex(w)
        assert probe[:24] in cs and sorted(probe[24:])==sorted(solved[j] for j in a)
        probes.append(w);lists.append(set())
        continue
    line=bytes.fromhex(k)
    x=probe[:24]+line[:12]+probe[24:33]+line[12:18]+probe[33:]+line[18:]
    v=bytes(int(m,16) for m in w)
    assert len(v)<=13 and play(x,v) in frames and k not in lists[i]
    if len(lists[i])%256==0:check(x,v,13)
    lists[i].add(k);hist[i][len(v)]+=1
assert len(lists)==2 and all(lists) and not lists[0]&lists[1]
print(json.dumps(dict(probes=probes,counts=list(map(len,lists)),histograms=hist,
    intersection=0,exchange=exchange,results_sha256=hashlib.sha256(r.stdout).hexdigest(),
    native=r.stderr.decode().splitlines(),search=search,audit=perf_counter()-start-search),indent=2))
