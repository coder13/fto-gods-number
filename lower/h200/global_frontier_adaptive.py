"""Account for overlaps with the adaptive centre construction.

One class at one starting partition selects a single route. The route
permutes edges and corner rows, preserving the histogram of the number
of covered corner rows per edge at that home class. All masses here are
oriented counts divided by 12. Internally these are integer counts.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from global_frontier_overlap import DEPTH_COUNTS, R, RETURN_SOURCE, cap, flatten, frontier, size
from model import require

COLOURS = R/'global-frontier-colours.tsv'
CHOICES = R/'global-frontier-adaptive.tsv'
PUZZLE = 31408133379194880000000
CLASSES = 48 * 15400**2


def profiles():
    home = defaultdict(Counter)
    seen = set()
    for line in COLOURS.read_text().splitlines():
        c, *raw = line.split()
        n, *counts = map(int,raw)
        require(sorted(c)==list('01234567') and len(counts)==3 and 0<n<=11520 and
                min(counts)>=0 and max(counts)>0 and (c,n) not in seen,'class data')
        seen.add((c,n))
        for d,m in enumerate(counts,13):
            if m:
                home[d,c][n] = m
    plain = defaultdict(Counter)
    for line in (R/'global-frontier-profile.tsv').read_text().splitlines():
        d,j,n,m = map(int,line.split())
        plain[d][n] += m
    scores = {}
    for d,expected in DEPTH_COUNTS.items():
        by_colour = {c:h for (i,c),h in home.items() if i==d}
        require(len(by_colour)==48 and flatten(by_colour)==plain[d] and
                size(plain[d])==expected,'same histogram as the unsplit bank')
        for c,h in by_colour.items():
            value = size(h)
            require(scores.setdefault(value,(d,h))==(d,h),'tie with different profile')
    require(len(scores)==24,'distinct values')
    return scores


def chosen(scores):
    used = Counter()
    dist = Counter()
    seen = set()
    shells = dict(tuple(map(int,row.split())) for row in
                  (R/'global-frontier-centres.tsv').read_text().splitlines())
    require(set(shells)==set(range(11)) and sum(shells.values())==15400**2,'depths')
    for line in CHOICES.read_text().splitlines():
        d,value,m = map(int,line.split())
        require(d in shells and m>0 and (d,value) not in seen and value in scores and
                scores[value][0]==min(15,23-d),'cutoff or duplicate')
        seen.add((d,value))
        dist[d] += m
        used[value] += m
    require(dist=={d:48*n for d,n in shells.items()},'class accounting by depth')
    hist = Counter()
    for value,m in used.items():
        for k,n in scores[value][1].items():
            hist[k] += n*m
    require(size(hist)==size(used) and sum(used.values())==CLASSES,'profile mass')
    return hist


def envelope(scores):
    # This cap requires no knowledge of the selected routes or profile
    # frequencies. The maximizing home class may change at each threshold.
    curves = [h for d,h in scores.values() if d==15]
    y = [0]*len(curves)
    worst = Counter()
    prev = 0
    for k in range(11520,0,-1):
        for i,h in enumerate(curves):
            y[i] += h[k]
        current = max(y)*CLASSES
        worst[k] = current-prev
        prev = current
    return worst


def report():
    scores = profiles()
    a = flatten(frontier())
    b = chosen(scores)
    loose = cap(a,envelope(scores))
    bound = cap(a,b)
    x,y = size(a),size(b)
    require(y==88222880976162985 and 0<=bound<=loose<=min(x,y),'reference totals')
    return dict(centre_source_sha256=RETURN_SOURCE,
                profiles_sha256=sha256(COLOURS.read_bytes()).hexdigest(),
                choices_sha256=sha256(CHOICES.read_bytes()).hexdigest(),
                source_classes=CLASSES,distinct_profiles=len(scores),
                frontier_positions=x,adaptive_positions=y,
                intersection_cap_any_single_route=loose,intersection_cap_selected=bound,
                guaranteed_gain_over_adaptive=x-bound,union_at_least=x+y-bound,
                unclassified_at_most=PUZZLE-(x+y-bound))


if __name__ == '__main__':
    print(json.dumps(report(),indent=2))
