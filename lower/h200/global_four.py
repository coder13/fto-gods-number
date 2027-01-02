"""Generate just the small orientation table for the four-turn theorem."""
from model import frames, group_actions, identity, literals, GEN, moves, require, step, solved
from neighbor_seeds import canonical

def paths():
    raw = literals(GEN)
    generators = list(zip(raw[:6],raw[6:12]))
    path = {(identity,identity):[]}
    for p,c in group_actions():
        for k,(a,b) in enumerate(generators):
            path.setdefault((step(p,a),step(b,c)),path[p,c]+[k])
    body = canonical(step(solved,moves[0])[24:])[0]
    result = {}
    for (p,c),w in path.items():
        result.setdefault(step(c,step(solved[:24]+body,p))[24:],w)
    return [result[step(f,m)[24:]] for f in frames for m in moves]

if __name__=='__main__':
    table = paths()
    require(len(table)==192,'orientation table')
    print('def routes : Array (List Orbit.Generator) := #[')
    print(',\n'.join('  '+str(row) for row in table))
    print(']')
