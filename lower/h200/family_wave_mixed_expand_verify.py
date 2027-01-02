"""Verify expanded positive rows and compare with the inverse input ledger."""
import argparse
from hashlib import sha256
from pathlib import Path
from time import perf_counter
from extend23 import check
from model import corner_tree, require
from run import parse


def verify(expanded, inverse, keys):
    corners = sorted(corner_tree())
    require(len(corners)==11520,'corner count')
    found, raw_by_key = set(), {}
    for key,raw,i,path in map(str.split,expanded.read_text().splitlines()):
        i=int(i)
        require(0<=i<11520 and (key,i) not in found,'duplicate row')
        require(raw_by_key.setdefault(key,raw)==raw,'inconsistent frame')
        check(corners[i]+bytes.fromhex(raw), [] if path=='-' else parse(path))
        found.add((key,i))
    names=keys.read_text().splitlines()
    prior={(names[int(z)],int(i)) for z,i,*_ in map(str.split,inverse.read_text().splitlines())}
    require(prior<=found,'inverse coverage missing')
    return len(found),len(prior),len(found-prior),len(raw_by_key)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('expanded','inverse','keys'):p.add_argument(name,type=Path)
    a=p.parse_args();t=perf_counter()
    print('expanded, inverse, further, bodies',*verify(a.expanded,a.inverse,a.keys),
          'sha256',sha256(a.expanded.read_bytes()).hexdigest(),'seconds',round(perf_counter()-t,3))
