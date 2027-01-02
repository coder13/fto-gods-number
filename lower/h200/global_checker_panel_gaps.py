"""Conditional corner gaps in the eight frozen neighbours, in fixed site order."""
from global_checker_complete3_panel import body, A, combinations, folder, gzip, Counter, require
from model import moves, solved, step
x=body(False)
keys=[]
for tri in combinations([36+3*j for j in A],3):
    for k in (1,2):
        y=bytearray(x)
        for j,i in enumerate(tri): y[i]=x[tri[(j+k)%3]]
        keys.append(bytes(y[24:]))
seen={s:set() for s in keys}
queue=[solved[:24]]
corners=set(queue)
for c in queue:
    for m in moves:
        d=step(c,m[:24])
        if d not in corners:
            corners.add(d)
            queue.append(d)
require(len(corners)==11520 and len(seen)==8,'domain')
for name in ('solutions','extra','panel','seven/panel'):
    with gzip.open(folder/(name+'.tsv.gz'),'rt') as f:
        for line in f:
            s=bytes.fromhex(line.split()[0])
            if s[24:] in seen:
                require(s[:24] in corners,'corner')
                seen[s[24:]].add(s[:24])
    if name.endswith('panel'):
        gaps=[corners-seen[k] for k in keys]
        counts=Counter(sum(c in g for g in gaps) for c in corners)
        print(name,[len(g) for g in gaps],sorted(counts.items()))
        print('pair intersections',sorted(len(a&b) for a,b in combinations(gaps,2)))
        require(sum(map(len,gaps))==(19283 if name.startswith('seven') else 55401),'union')
from model import group_actions
for key in keys:
    images=[z for p,c in group_actions() if (z:=step(c,step(solved[:24]+key,p))[24:]) in seen]
    require(images==[key],'nontrivial in-panel symmetry')
