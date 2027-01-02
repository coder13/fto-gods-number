"""Standard-library check of the positive 60-site witnesses, counts and overlaps."""
import gzip, json, hashlib, itertools
from collections import Counter
from pathlib import Path
from operator import itemgetter
ROOT=Path(__file__).resolve().parent
def raw(p):return gzip.decompress((ROOT/p).read_bytes())
def sha(x):return hashlib.sha256(x).hexdigest()
def info(p):return json.loads((ROOT/p).read_text())
def turn(x,p):return bytes(x[j] for j in p)
def decode(w):return bytes(int(c,16) for c in w)
data=(ROOT/'upper-here/model.txt').read_bytes()
assert sha(data)=='31c9df5884d71c1f0b60ca9f50c89b13772ed07f8e23a92fd9cc458f662b465e'
m=iter([bytes(map(int,l.split())) for l in data.decode().splitlines()])
moves=list(itertools.islice(m,16));goals=list(itertools.islice(m,12));solved=goals[0]
A,B,sites=next(m),next(m),next(m)
G=[(v[:60],v[60:]) for v in itertools.islice(m,576)]
selected=list(m)
I=bytes(range(60))
for i,p in enumerate(moves):
    assert turn(p,moves[i^8])==I and turn(p,p)==moves[i^8]
for p,c in G:
    assert bytes(sorted(p))==bytes(sorted(c))==I
    assert set(p[:24])==set(range(24))
    pi=bytes(p.index(j) for j in I)
    assert all(turn(pi,turn(a,p)) in moves for a in moves)
    assert all(turn(c,turn(g,p)) in goals for g in goals)
# Corner BFS uses the complete alphabet and no checkerboard factorization.
todo=[solved[:24]];seen=set(todo)
for row in todo:
    for p in moves:
        y=turn(row,p[:24])
        if y not in seen:seen.add(y);todo.append(y)
assert len(seen)==11520
corners=sorted(seen)
pad=bytes(196);maps=[p+pad for p in moves]
def replay(x,w):
    assert 0<len(w)<=23
    ix=I
    for a in w[::-1]:ix=ix.translate(maps[a])
    assert ix.translate(x+pad) in goals
def runcount(w):return 1+sum((a%8 in A)!=(b%8 in A) for a,b in zip(w,w[1:]))
summary=info('panel/summary.json')
assert sha((ROOT/'panel/manifest.json').read_bytes())==summary['manifest']
bodies={};images=set()
for v in info('panel/manifest.json')['bodies']:
    name=str(v['slice'])+'/'+str(v['sample'])
    body=bytes.fromhex(v['body']);bodies[name]=body
    assert bytes(body[j-24] for j in sites)==selected[v['slice']]
    orbit={turn(c,turn(solved[:24]+body,p))[24:] for p,c in G}
    assert len(orbit)==576 and not images&orbit
    images.update(orbit)
assert len(bodies)==48
# One byte per corner in manifest order. Zero means the six-run ledger had no entry.
# Replaying every six-run word requires the separate bulk file.
prices = raw('panel/lengths.bin.gz')
assert sha(prices) == "481b48299863de01d87c5f81aff4b61dde208f5a561476638d0473d1e5fb2124"
assert len(prices) == len(bodies)*len(corners)
six = {}
count = {}
for j, name in enumerate(bodies):
    row = prices[j*11520:(j+1)*11520]
    assert max(row) <= 23
    count[name] = Counter(d for d in row if d)
    six.update({(name,i): d for i,d in enumerate(row) if d})

if (ROOT/'panel/witnesses.tsv.gz').is_file():
    ledger = raw('panel/witnesses.tsv.gz')
    assert sha(ledger) == summary['ledger']
    remaining = six.copy()
    for line in ledger.splitlines():
        name, i, text = line.decode().split()
        i, w = int(i), decode(text)
        assert remaining.pop((name,i)) == len(w) and runcount(w) <= 6
        replay(corners[i]+bodies[name],w)
    assert not remaining
    print('Replayed every six-run witness against the recorded lengths.')
else:
    print('Using six-run lengths only. Full six-run word replay skipped.')
for v in summary['rows']:
    for d in (21,22,23):
        assert sum(n for k,n in count[v['body']].items() if k<=d)==v['le'+str(d)]
for d in (21,22,23):
    n=sum(n for hist in count.values() for k,n in hist.items() if k<=d)
    assert n==summary['totals']['le'+str(d)]
    print('six runs within',d,n)
# Body disjointness of all inverse transfers from the final ledgers through two turns.
actions={I,*moves}|{turn(p,q) for p in moves for q in moves}
assert len(actions)==225
all_bodies=set();positive=0
for tag in ('6','23','4','20'):
    name='Slice'+tag+'Sample1';folder='certificates/slice'+tag+'/'
    meta=info(folder+'manifest.json')[name]
    source=raw(folder+name+'.txt.gz')
    assert sha(source)==meta['ledger_sha256'] and sha(raw(folder+'Family'+name+'.lean.gz'))==meta['lean_sha256']
    lines=source.decode().splitlines()
    body=bodies[tag+'/1'];assert lines[0]=='FTO1 '+body.hex()
    hist=Counter()
    for c,w in zip(corners,lines[1:],strict=True):
        replay(c+body,decode(w));hist[len(w)]+=1
    assert meta['at_23']==hist[23] and meta['rows']==11520
    for a in actions:
        depth=0 if a==I else 1 if a in moves else 2
        y=turn(solved[:24]+body,a)
        orbit={turn(c,turn(y,p))[24:] for p,c in G}
        assert len(orbit)==576 and not all_bodies&orbit
        all_bodies.update(orbit)
        positive+=len(orbit)*sum(n for k,n in hist.items() if k+depth<=23)
    print(name,'all solutions checked',dict(sorted(hist.items())))
print('Distinct bodies in two-step expansion',len(all_bodies))
print('Positive framed states using the four ledgers and affordable exits',positive)
print('Corresponding project orbits',positive//576)
# Exact overlap within the named panel only.
prior={}
for l in raw('audit/previous.tsv.gz').splitlines():
    n,i,w=l.decode().split();i=int(i)
    replay(corners[i]+bodies[n],decode(w))
    assert (n,i) not in prior
    prior[n,i]=len(w)
assert len(prior)==8739 and sum(n<=21 for n in prior.values())==463
print('Previous union',len(prior))
cost=prior.copy()
def report():
    print('Panel union at 21, 22, 23',*(sum(x<=d for x in cost.values()) for d in (21,22,23)))
for key, length in six.items():
    cost[key] = min(cost.get(key,24), length)
report()
for tag in ('6','23','4','20'):
    src=raw('certificates/slice'+tag+'/Slice'+tag+'Sample1.txt.gz')
    for i,w in enumerate(src.splitlines()[1:]):
        key=(tag+'/1',i)
        cost[key]=min(cost.get(key,24),len(w))
report()

# Compare like-for-like on the selected 192. These rows are inside the 48 bodies.
receipts = ROOT.parents[1] / 'lower/h200/center-fibers-audit/pi-panel-receipts.jsonl.gz'
with gzip.open(receipts, 'rt') as stream:
    subset = set()
    for r in map(json.loads, stream):
        n = f"{r['slice']}/{r['sample']}"
        i = r['corner']
        assert corners[i] + bodies[n] == bytes.fromhex(r['state'])
        subset.add((n,i))
assert len(subset) == 192
totals = [sum(cost[k] <= d for k in subset) for d in (21,22,23)]
print('Selected 192 within 21, 22, 23', *totals)
assert totals == [64,123,192]
