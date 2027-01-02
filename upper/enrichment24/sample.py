"""Deterministic case-control design. No solver outcomes enter the selection."""
from collections import defaultdict, Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'lower/h200'))
from model import (group_actions, identity, solved, frames, play, step, undo,
                   require, witness, corner_tree)
from audit_rows import physical_play, physical_maps, native_end
from positive import convert, stickers32

U=ROOT/'upper/results'
OUT=Path(__file__).resolve().parent/'results'
SEED='FTO-24-matched-v1'
HASHES={'run32/pointwise766.starts':'43c40803f0e61dd51d4437e677b9de4dafbbdefe713719e5ed3f963466eda2a1',
        'run32/points.tsv':'a5825c30fc5c174e38d129e00c062ae17f7f1c02b0cef8efdaca4c2ca9523c6a',
        'mixed31/mixed31-late.tsv':'5ce2252c68ea82376ff681c81193583f5070b6e87318d291fc44b0abc78b342b',
        'repair/ten29.tsv.gz':'6759c2b41841e5d89f4f43c183fe86084c95381953873ca9d23b38fb4234917b'}
GOALS={step(stickers32.SOLVED,p) for p in stickers32.frames()}
FACES={convert.move(s):s for s in stickers32.moves()}
PURE=[c for p,c in group_actions() if p==identity]
ACTIONS=[(p,c+bytes(196)) for p,c in group_actions()]
assert len(ACTIONS)==576 and len(PURE)==12

def rank(*tags):
    return sha256((SEED+'|'+str(tags)).encode()).hexdigest()

def canonical(x,edge=False):
    table=x+bytes(196)
    return min((p[24:36] if edge else p).translate(table).translate(c) for p,c in ACTIONS).hex()

def body(d):
    return ''.join(d[9*i+3:9*i+9] for i in range(8))

def physical(s):
    return bytes(map(int,s))

def digits(s):
    return ''.join(map(str,s))

def turn(word):
    return list(map(convert.move,word.split()))

def fmt(moves):
    return ''.join(format(m,'x') for m in moves)

def notation(moves):
    return ' '.join(FACES[m] for m in moves)

def replay(raw,word):
    y=physical_play(raw,word,physical_maps())
    x=convert.project(raw)
    f=native_end(x,word)
    require(f in frames and y in GOALS and convert.project(y)==f and play(x,word)==f,'word replay')
    return f

def make(pair,source,arm,fold,family,slot,raw,scramble,archived):
    x=convert.project(raw)
    require(x[:4]==solved[:4],'fixed corner')
    generated=physical_play(stickers32.SOLVED,scramble,physical_maps())
    t=convert.project(generated)
    require(play(solved,scramble)==t==native_end(solved,scramble),'scramble replay')
    require(t in [step(c,x) for c in PURE],'scramble has different body or corners')
    require(canonical(t)==canonical(x) and canonical(t,True)==family,'orbit mismatch')
    if archived:
        replay(raw,turn(archived))
    return dict(id=pair+arm,pair=pair,source=source,arm=arm,fold=fold,edge=family,slot=slot,
                raw=digits(raw),native=x.hex(),orbit=canonical(x),state=t.hex(),
                scramble=fmt(scramble),scramble_faces=notation(scramble),source_word=archived)

def mixed():
    lines=(U/'mixed31/mixed31-late.tsv').read_text().splitlines()
    late={d:w for d,w in (line.split('\t') for line in lines)}
    catalog={body(line.split()[0]) for line in gzip.open(U/'repair/ten29.tsv.gz','rt')}
    groups=defaultdict(list)
    for d,w in late.items():
        require(body(d) in catalog,'not in mixed frame')
        groups[body(d)].append(d)
    require(len(groups)==251 and len(catalog)==27734 and len(late)==475,'mixed census')
    # A build-only smoke test used the first position. Reserve its whole family.
    smoke=body(lines[0].split()[0])
    corners=sorted(c for c in corner_tree() if c[:4]==solved[:4])
    require(len(corners)==960,'fixed corners')
    seen={canonical(convert.project(physical(next(iter(late)))),True)}
    rows=[]
    for b in sorted(groups,key=lambda b:rank(31,'body',b)):
        if b==smoke: continue
        d=min(groups[b],key=lambda x:rank(31,'case',x))
        raw=physical(d)
        x=convert.project(raw)
        edge=canonical(x,True)
        if edge in seen: continue
        seen.add(edge)
        w=turn(late[d])
        f=replay(raw,w)
        recolor,=[c for c in PURE if step(c,f)==solved]
        # Sample a different fixed corner on this exact physical base. By
        # construction it is outside the complete list of 475 late rows.
        for c in sorted(corners,key=lambda c:rank(31,'control',b,c)):
            other=bytearray(raw)
            for i,z in enumerate(c):
                k=9*convert.native.index(solved[i])+i//8
                other[k]=convert.native.index(z)
            other=bytes(other)
            y=convert.project(other)
            require(y==c+x[24:] and body(digits(other))==b,'control frame')
            if digits(other) not in late and canonical(y)!=canonical(x):break
        else:raise ValueError('no control')
        idx=len(rows)//2
        pair=f'M{idx:02}'
        args=('development' if idx<8 else 'holdout',edge,None)
        rows.append(make(pair,31,'H',*args,raw,undo(w),late[d]))
        scramble=witness(undo(w),step(recolor,c))
        rows.append(make(pair,31,'C',*args,other,scramble,None))
        if len(rows)==64:break
    return rows

def catalogue():
    slots={d:int(s) for s,d in (line.split() for line in (U/'run32/pointwise766.starts').read_text().splitlines())}
    src=defaultdict(list)
    words={}
    for line in (U/'run32/points.tsv').read_text().splitlines():
        d,w=line.split('\t')
        words[d]=w
        src[body(d)].append(d)
    require(len(words)==110361 and set(words)==set(slots),'catalogue reconciliation')
    cells=defaultdict(lambda:defaultdict(list))
    for b,group in src.items():
        hard=[d for d in group if len(words[d].split())==32]
        controls=[d for d in group if len(words[d].split())<32]
        if not hard or not controls:continue
        slot,={slots[d] for d in group}
        edge=canonical(convert.project(physical(group[0])),True)
        cells[slot][edge].append((b,hard,controls))
    require(len(cells)==16 and sum(len(b) for g in cells.values() for b in g.values())==490,
            'matched blocks')
    # Stratify slots by number of distinct edge classes, one out of
    # every four for development. Never reuse a selected edge class.
    order=sorted(cells,key=lambda s:(len(cells[s]),rank(32,'slot',s)))
    dev={min(order[i:i+4],key=lambda s:rank(32,'fold',s)) for i in range(0,len(order),4)}
    rows=[]
    seen=set()
    for fold,selected,goal in [('development',dev,8),('holdout',set(cells)-dev,24)]:
        use=sorted(selected,key=lambda s:(len(cells[s]),rank(32,'order',s)))
        n=0
        while n<goal:
            before=n
            for s in use:
                keys=set(cells[s])-seen
                if not keys:continue
                edge=min(keys,key=lambda x:rank(32,'edge',x))
                seen.add(edge)
                for b,h,c in sorted(cells[s][edge],key=lambda z:rank(32,'base',z[0])):
                    pair=f'P{len(rows)//2:02}'
                    part=[]
                    for arm,group in [('H',h),('C',c)]:
                        d=min(group,key=lambda x:rank(32,'pick',x))
                        part.append(make(pair,32,arm,fold,edge,s,physical(d),undo(turn(words[d])),words[d]))
                    if part[0]['orbit']==part[1]['orbit']: continue
                    rows.extend(part)
                    n+=1
                    break
                if n==goal:break
            require(n>before,'cannot fill held-out slots')
    return rows

def select():
    for name,digest in HASHES.items():
        require(sha256((U/name).read_bytes()).hexdigest()==digest,name)
    rows=mixed()+catalogue()
    require(len(rows)==len({r['orbit'] for r in rows})==128,'duplicate symmetry orbit')
    require(len({r['edge'] for r in rows})==64,'overlapping family')
    for key in ('edge','slot'):
        groups=[{r[key] for r in rows if r['fold']==f and r[key] is not None}
                for f in ('development','holdout')]
        require(groups[0].isdisjoint(groups[1]),'holdout leakage')
    for a,b in zip(rows[::2],rows[1::2]):
        require(a['pair']==b['pair'] and a['native'][48:]==b['native'][48:] and
                a['native'][:48]!=b['native'][:48],'unmatched pair')
    # Preserve temporal locality within a pair. Randomize which arm goes first.
    return sorted(rows,key=lambda r:(r['fold'],rank('pair',r['pair']),rank('first',r['id'])))

if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    data=select()
    raw=''.join(json.dumps(r,sort_keys=True)+'\n' for r in data)
    path=OUT/'sample.jsonl'
    if path.exists():require(raw==path.read_text(),'sample was changed')
    else:path.write_text(raw)
    print('sample',sha256(raw.encode()).hexdigest(),Counter((r['source'],r['fold']) for r in data))
    print('catalogue slots',Counter(r['slot'] for r in data if r['slot'] is not None))
