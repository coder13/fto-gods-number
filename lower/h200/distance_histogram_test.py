"""Compare a complete shallow histogram with unrestricted word enumeration."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

from distance_histogram import histogram
from model import corner_tree, frames, play, require, solved, undo
from run import parse, read


def check(folder):
    plan=read(folder/'plan.json')
    depth=plan['depth']
    require(depth<=4,'test is limited to depth four')
    body=play(solved,parse(plan['base']))[24:]
    found={}
    for d in range(depth+1):
        for word in product(range(16),repeat=d):
            for frame in frames:
                x=play(frame,undo(word))
                if x[24:]==body and x[:24] in corner_tree():
                    found.setdefault(x[:24],d)
    result=histogram(folder)
    require(result['counts']==dict(sorted(Counter(found.values()).items())),
            'histogram differs from unrestricted search')
    require(result['beyond_or_unresolved']==11520-len(found),'missing count')
    print('unrestricted histogram agrees',result['counts'])


if __name__=='__main__':
    check(Path(sys.argv[1]))
