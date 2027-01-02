"""Collect all eight normalized images per order-six start before any search.

The join uses two equality patterns, one for each palette. The permutation
relating the centre strings is unique because every colour occurs. Retain
every (start, transporter, corner) behind a key. A common key itself never
certifies a solution. Run with --output DIRECTORY for the packed groups.
"""
import argparse
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path

from model import group_actions,require,step,solved,play,frames
from order_six import targets
from six_lifts import images
from six_mixed_groups import partition,perm,ID
from six_mixed import action,inv
from six_mixed_witnesses import rename_back
from inverse_six_test import conjugate

GROUP=group_actions()
PALETTE=frozenset([36,37,38,41])
SITE=tuple(tuple(i for i,x in enumerate(solved[36:]) if (x in PALETTE)==b) for b in (True,False))


def pattern(x):
    # 24 two-bit digits are sufficient. Decode colours in order of first use.
    bits=0
    labels=[]
    for part in SITE:
        seen={}
        for j in part:
            v=seen.setdefault(x[j],len(seen))
            bits=(bits<<2)|v
        require(len(seen)==4,'invalid palette count')
        labels.extend(seen)
    return bits,bytes(labels)


def relative(left,right):
    lut=dict(zip(left,right))
    require(len(lut)==len(set(lut.values()))==8,'incomplete palette tag')
    return bytes(lut[i] for i in ID)


def build(q):
    # For each body find all distinct normalizations, including the action
    # that restores the original coordinate system for the final replay.
    cache={}
    table=defaultdict(lambda:defaultdict(list))
    for i,x in enumerate(q):
        body=x[24:]
        if body not in cache:
            by_body={}
            for g,(p,c) in enumerate(GROUP):
                if c[x[p[24]]]!=24:continue
                y=step(c,step(x,p))
                by_body.setdefault(y[24:],g)
            require(len(by_body)==8 and set(by_body)=={y[24:] for y in images(x)},'body images')
            cache[body]=by_body
        for b,g in cache[body].items():
            p,c=GROUP[g]
            corner=step(c,step(x,p[:24]))
            center=b[12:]
            code,tag=pattern(center)
            table[b[:12],code][tag].append((i,g,corner))
    return table


def audit(q,table):
    census=Counter()
    groups=defaultdict(list)
    checked=set()
    digest=sha256()
    for key,bucket in sorted(table.items()):
        edge,code=key
        first=None
        ids=set()
        for tag,rows in sorted(bucket.items()):
            for i,g,corner in rows:
                p,c=GROUP[g]
                y=step(c,step(q[i],p))
                require(y[:24]==corner and y[24:36]==edge,'corner or edge label')
                z=y[36:]
                require(pattern(z)==(code,tag),'colour tag')
                if first is None:first=z,tag
                require(partition(z)==partition(first[0]),'bad canonical pattern')
                mapping=relative(first[1],tag)
                require(mapping==perm(first[0],z) and
                        all(mapping[a-36]==b for a,b in zip(first[0],z)),'palette action')
                require((i,y) not in checked,'duplicate orientation')
                checked.add((i,y))
                ids.add(i)
                digest.update(i.to_bytes(2,'little')+g.to_bytes(2,'little')+y)
        groups[tuple(sorted(ids))].append(key)
        census[len(bucket)]+=1
    require(len(checked)==8*len(q) and all((i,y) in checked for i,x in enumerate(q)
            for y in images(x)),'missing orientation')
    require(sorted(i for ids in groups for i in ids)==list(range(len(q))),'groups overlap or omit IDs')
    n=sum(census.values())
    return dict(starts=len(q),orientations=len(checked),groups=len(groups),
                groups_by_starts=dict(sorted(Counter(map(len,groups)).items())),
                distinct_edge_keys=len({k[0] for k in table}),
                bodies=sum(k*v for k,v in census.items()),patterns=n,
                patterns_by_body_count=dict(sorted(census.items())),rows_sha256=digest.hexdigest())


def write(table,directory):
    directory.mkdir()
    with (directory/'groups.tsv').open('x') as f:
        print('edges\tpattern\tlabels\tcase\taction\tcorners',file=f)
        for (edge,code),bucket in sorted(table.items()):
            for tag,rows in sorted(bucket.items()):
                for i,g,corner in rows:
                    print(edge.hex(),f'{code:012x}',tag.hex(),i,g,corner.hex(),sep='\t',file=f)


def test_transport(q,words):
    # Check the endpoint and all restored words for actual witnessed cases.
    # A maps solved to its recolouring, so c t A^-1 is also an ordinary image.
    actions=set(GROUP)
    for p,c in GROUP:
        a=action(p,c)
        require((inv(a),c) in actions,'lift action outside ordinary group')
        require(step(solved,a)==step(c,solved),'solved lift')
    n=0
    for i,w in words.items():
        x=q[i]
        expected=play(x,w)
        for g,(p,c) in enumerate(GROUP):
            if c[x[p[24]]]!=24:continue
            y=step(c,step(x,p))
            v=[conjugate(p)[m] for m in w]
            require(play(y,v)==step(c,step(expected,p)) in frames and
                    list(rename_back(p,v))==list(w),'transported solution')
            n+=1
    require(n==48*len(words),'lost transporter')
    return n


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    from six_mixed_witnesses import samples
    q=targets()
    table=build(q)
    info=audit(q,table)
    info['solution_transports']=test_transport(q,samples(q))
    if args.output:write(table,args.output)
    print(json.dumps(info,indent=2))

if __name__=='__main__':main()
