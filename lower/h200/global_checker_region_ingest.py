"""Audit a frozen target region and union replayed ≤23 witnesses into sparse masks.

Input witness rows are SHA256(state bytes), state hex, solving scramble hex,
separated by tabs. Only positive witnesses are accepted.
"""
import argparse
from collections import defaultdict
from hashlib import sha256
import gzip
import json
from pathlib import Path

from extend23 import check
from family_wave_mixed_incidence_verify import AS, BS
from global_checker_target_ownership import Canonical
from global_checker_target_shards import group_check, NC

from model import corner_tree, parity, require, solved


class Region:
    def __init__(self,path):
        meta=json.loads((path/'manifest.json').read_text())
        for name in ('bodies.tsv','corners.tsv','targets.tsv','provenance.tsv'):
            require(sha256((path/name).read_bytes()).hexdigest()==meta['sha256'][name],
                    'region file hash '+name)
        def indexed(name):
            rows=[line.split('\t') for line in (path/name).read_text().splitlines()]
            require([int(i) for i,_ in rows]==list(range(len(rows))),'index order')
            return [bytes.fromhex(x) for _,x in rows]
        bodies=indexed('bodies.tsv');corners=indexed('corners.tsv')
        require(len(bodies)==len(set(bodies))==8192 and corners==sorted(corner_tree())
                and len(corners)==NC,'region dimensions')
        can=Canonical();group_check()
        edges=sorted({b[:12] for b in bodies})
        require(len(edges)==32,'edge count')
        for edge in edges:
            require(sorted(edge)==list(range(24,36)) and parity(edge)==0,'edge legality')
            images=[bytes(get(solved[:24]+edge+solved[36:])).translate(c)
                    for get,c in can.edge]
            require(min(images)==edge and images.count(edge)==1,'free canonical edge')
        palettes=(AS,BS)
        expected={col:sum(solved[i]==col for i in range(36,60))
                  for col in set(solved[36:])}
        for bi,b in enumerate(bodies):
            require(len(b)==36 and b[:12]==edges[bi//256],'edge layout')
            require(all(sum(v==col for v in b[12:])==n for col,n in expected.items())
                    and set(b[12:])<=set(expected),'centre counts')
            for sites in palettes:
                require(sorted(b[i-24] for i in sites)==sorted(solved[i] for i in sites),
                        'centre palette')
        self.bodies=bodies;self.corners=corners
        self.body_ids={b:i for i,b in enumerate(bodies)}
        self.corner_ids={c:i for i,c in enumerate(corners)}
        self.manifest_sha=sha256((path/'manifest.json').read_bytes()).hexdigest()
        targets=dict(line.split('\t') for line in (path/'targets.tsv').read_text().splitlines())
        provenance=[line.split('\t') for line in (path/'provenance.tsv').read_text().splitlines()]
        require(len(targets)==len(provenance)==64 and {r[0] for r in provenance}==set(targets),
                'screen dimensions')
        for key,e,b,c in provenance:
            require(0<=int(e)<32 and 0<=int(b)<256 and 0<=int(c)<NC,'screen index')
            state=corners[int(c)]+bodies[256*int(e)+int(b)]
            require(state.hex()==targets[key] and sha256(state).hexdigest()==key,'screen key')

    def locate(self,state):
        require(len(state)==60,'state length')
        require(state[24:] in self.body_ids and state[:24] in self.corner_ids,'outside region')
        return self.body_ids[state[24:]],self.corner_ids[state[:24]]


def ingest(region,paths):
    # Retain the shortest lexicographically least verified scramble per key.
    best={};counts=defaultdict(int);events=[]
    for path in paths:
        new=dups=0
        data=gzip.decompress(path.read_bytes()).decode() if path.suffix=='.gz' else path.read_text()
        for line in data.splitlines():
            key,raw,word=line.split('\t')
            state=bytes.fromhex(raw);require(sha256(state).hexdigest()==key,'state digest')
            b,c=region.locate(state)
            require(len(word)<=23 and all(x in '0123456789abcdef' for x in word),'scramble')
            w=tuple(int(x,16) for x in word)
            check(state,w)
            target=(b,c);candidate=(len(w),w)
            if target in best:
                dups+=1
                if candidate<best[target]:best[target]=candidate
            else:
                new+=1;best[target]=candidate
        events.append(dict(source=path.name,new=new,duplicates=dups))
    return best,events


def export(region,best,out):
    masks=bytearray(len(region.bodies)*1440);lines=[]
    for (b,c),(_,w) in sorted(best.items()):
        masks[b*1440+c//8] |= 1<<(c%8)
        state=region.corners[c]+region.bodies[b]
        lines.append('\t'.join((sha256(state).hexdigest(),state.hex(),
                                 ''.join(format(m,'x') for m in w)))+'\n')
    data=''.join(lines).encode()
    (out/'witnesses.tsv.gz').write_bytes(gzip.compress(data,mtime=0))
    (out/'proven.bin.gz').write_bytes(gzip.compress(masks,mtime=0))
    return dict(witness_sha256=sha256(data).hexdigest(),mask_sha256=sha256(masks).hexdigest())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('output',type=Path)
    p.add_argument('witnesses',type=Path,nargs='*')
    a=p.parse_args();region=Region(a.region)
    best,events=ingest(region,a.witnesses)
    reverse,_=ingest(region,list(reversed(a.witnesses)))
    repeated,_=ingest(region,a.witnesses+a.witnesses)
    require(best==reverse==repeated,'merge order')
    a.output.mkdir(parents=True,exist_ok=False)
    hashes=export(region,best,a.output)
    report=dict(region_manifest_sha256=region.manifest_sha,positions=len(region.bodies)*NC,
                proven=len(best),unknown=len(region.bodies)*NC-len(best),events=events,
                reverse_equal=True,repeated_new=0,**hashes,
                scope='Only supplied replayed witnesses; unknown targets remain open.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
