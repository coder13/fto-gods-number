"""Reconstruct the five-turn body ledger without trusting its new key list.

The earlier two completion lists are inputs. The six 20-turn anchors
in five-turn.zip authorize extending the solved-body radius through five.
This script runs only native replays, never the supplied code.
"""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile
from extend23 import check
from model import corner_tree, moves, require, solved, step
from neighbor_seeds import canonical, BODY_GET, TRANSLATE
from run import parse

R = Path(__file__).resolve().parent/'results'


def table(path):
    rows = [bytes.fromhex(line.split()[0]) for line in path.read_text().splitlines()]
    require(len(set(rows))==len(rows) and all(len(b)==36 for b in rows),'target keys')
    return set(rows)


def expand(roots,n):
    yield roots
    layer = set(roots)
    reached = set(roots)
    for _ in range(n):
        layer = {canonical(step(solved[:24]+b,m)[24:])[0]
                 for b in layer for m in moves} - reached
        reached.update(layer)
        yield layer


def weak_patterns():
    """Independently rank centre partitions in native first-occurrence order."""
    palettes = ((36,37,38,41),(39,40,42,43))
    slots = [[i for i in range(36,60) if solved[i] in group] for group in palettes]
    require(list(map(len,slots))==[12,12],'centre orbits')

    def partitions(prefix, counts):
        if len(prefix)==12:
            yield prefix
        else:
            for v in range(min(4,len(counts)+1)):
                if v<len(counts) and counts[v]==3:
                    continue
                more = counts.copy()
                more[v] = more.get(v,0)+1
                yield from partitions(prefix+(v,),more)

    parts = list(partitions((),{}))
    index = {p:i for i,p in enumerate(parts)}
    require(len(index)==len(parts)==15400,'partition universe')

    def rank(x):
        p = 0
        for side,palette in zip(slots,palettes):
            labels = {}
            order = tuple(labels.setdefault(x[i],len(labels)) for i in side)
            require(set(labels)==set(palette),'centre labels')
            p = 15400*p+index[order]
        return p

    anchor = 221079353
    state = bytearray(solved)
    for side,palette,j in zip(slots,palettes,divmod(anchor,15400)):
        for i,t in zip(side,parts[j]):
            state[i] = palette[t]
    orbit = {rank(solved[:24]+bytes(get(state)).translate(t))
             for get,t in zip(BODY_GET,TRANSLATE)}
    require(rank(state)==anchor and anchor in orbit and len(orbit)==6,'weak target orbit')
    return rank,orbit


def verify_archive(folder,ball,closed):
    corners = set(corner_tree())
    roots = set()
    answers = set()
    with ZipFile(folder/'five-turn.zip') as f:
        for j in range(6):
            blob = gzip.decompress(f.read(f'proofs/{j}/ledger.tsv.gz'))
            body = None
            seen = set()
            for line in blob.decode().splitlines():
                raw,solution = line.split()
                x = bytes.fromhex(raw)
                if body is None:
                    body = x[24:]
                require(x[24:]==body and x[:24] not in seen,'anchor row')
                seen.add(x[:24])
                check(x,parse(solution),20)
                answers.add((raw,solution))
            require(seen==corners and body==canonical(body)[0],'corner fibre')
            roots.add(body)
    require(len(roots)==6 and set.union(*expand(roots,3))==ball,'neighbourhood equality')
    supplied = {tuple(row.split()) for row in (folder/'ten-answers.tsv').read_text().splitlines()}
    require(len(supplied)==10,'ten gap records')
    for raw,solution in supplied:
        check(bytes.fromhex(raw),parse(solution),20)
    require({raw for raw,_ in supplied}<={raw for raw,_ in answers},'missing anchor case')
    old = table(folder/'completed-3234.txt')
    require(len(old)==3234 and old|ball==closed and len(closed-old)==8645,'earlier ledger')
    require(closed==table(folder/'completed-11879.txt'),'merged list')


def batch_keys(path):
    from ledger import verify
    evidence = json.loads((path/'proofs.json').read_text())
    gaps = (R/'global-return-gaps.tsv').read_bytes()
    require(sha256(gaps).hexdigest()==evidence['gaps_sha256'],'gap list digest')
    rows = gaps.decode().splitlines()
    result = set()
    for key,item in evidence['families'].items():
        require(key==str(int(key)) and 0<=int(key)<len(rows),'batch id')
        data = (path/(key+'.txt.gz')).read_bytes()
        require(sha256(gzip.decompress(data)).hexdigest()==item['sha256'],'batch ledger digest')
        _,_,code,n,maximum,last,_ = verify(int(key),data)
        require(code==item['body']==rows[int(key)].split()[0],'batch identity')
        require(n==item['rows']==11520 and maximum==item['max_length']<=23
                and last==item['at_23'],'batch totals')
        result.add(bytes.fromhex(code))
    require(len(result)==len(evidence['families']),'duplicate batch keys')
    return result


def audit(folder=None,emit=None,batch=None):
    old = table(R/'global-return-completed.tsv')
    extra = table(R/'family-wave/seams-additional.txt')
    require(len(old)==2541 and len(extra)==672 and not old&extra,'initial keys')
    shells = list(expand({solved[24:]},5))
    ball = set.union(*shells)
    require(len(ball)==10128,'five-turn body ball')
    closed = old|extra|ball
    if folder:
        verify_archive(folder,ball,closed)
    initial = len(closed)
    new = batch_keys(batch) if batch else set()
    closed |= new
    orders = Counter()
    rank,weak = weak_patterns()
    weak_orders = Counter()
    require(len(BODY_GET)==len(TRANSLATE)==576,'group')
    for b in closed:
        x = solved[:24]+b
        images = [bytes(get(x)).translate(t) for get,t in zip(BODY_GET,TRANSLATE)]
        h = images.count(b)
        require(b==min(images) and h>0 and 48%h==0,'canonical body')
        orders[h] += 1
        if rank(x) in weak:
            weak_orders[h] += 1
    raw = ''.join(b.hex()+'\n' for b in sorted(closed)).encode()
    if emit:
        emit.write_bytes(raw)
    census = json.loads((R/'symmetry-census.json').read_text())
    total = sum(census['body_classes_by_stabilizer'].values())
    return dict(keys_sha256=sha256(raw).hexdigest(),input_family_count=len(old|extra),
                five_turn_shells=list(map(len,shells)),five_turn_count=len(ball),
                overlap_with_inputs=len(ball&(old|extra)),before_batch=initial,
                batch=len(new),added_from_batch=len(closed)-initial,completed=len(closed),
                total=total,remaining=total-len(closed),orders=dict(sorted(orders.items())),
                weak_orbit=sorted(weak),weak_orders=dict(sorted(weak_orders.items())),
                weak_positions=sum(n*(48//h)*11520 for h,n in weak_orders.items()),
                positions_in_completed_families=sum(n*(48//h)*11520 for h,n in orders.items()))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive',type=Path,help='directory of the independent five-turn snapshot')
    p.add_argument('--batch',type=Path,help='replay and merge extra family-wave ledgers')
    p.add_argument('--emit',type=Path,help='write sorted canonical keys')
    args = p.parse_args()
    print(json.dumps(audit(args.archive,args.emit,args.batch),indent=2))
