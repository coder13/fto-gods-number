"""Check third-turn certificates against the global near-complete gap index."""
from collections import Counter
from three_turn import main, ROOT
from neighbor_seeds import ACTIONS
from model import corner_tree

def audit(states):
    bodies={x[24:] for x in states}
    corners=sorted(corner_tree())
    counts=Counter()
    for line in (ROOT/'lower/h200/results/global-return-gaps.tsv').open():
        raw,h,absent,*ids=line.split()
        body=bytes.fromhex(raw)
        # Transform the canonical gap into the oriented frame of each
        # candidate. Compare full states, including corners.
        covered=set()
        for p,c in ACTIONS:
            target=bytes(c[body[j-24]] for j in p[24:])
            if target not in bodies: continue
            for i in map(int,ids):
                if i in covered: continue
                corner=corners[i]
                x=bytes(c[corner[j]] for j in p[:24])+target
                if x in states: covered.add(i)
        counts['filled']+=len(covered)
        counts['touched']+=bool(covered)
        counts['completed']+=len(covered)==len(ids)
    print('indexed missing orbits filled',counts['filled'],
          'families with a fill',counts['touched'],'families completed',counts['completed'])

if __name__=='__main__':
    audit(main())
