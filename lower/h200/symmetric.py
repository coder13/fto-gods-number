"""Construct legal full-symmetry bodies by conjugating pure three-cycles."""
from model import identity, moves, play, require, solved, stabilizer, undo
from run import fmt


def orbit(i):
    sites = [i]
    for j in sites:
        for m in moves:
            if m[j] not in sites:
                sites.append(m[j])
    return sorted(sites)


def cycles(seed):
    p = play(identity, seed)
    diff = [i for i in range(24, 60) if i != p[i]]
    require(len(diff) == 3, 'seed projection')
    i = min(diff)
    a = (i, p[i], p[p[i]])
    paths = {a: []}
    queue = [a]
    for t in queue:
        for j, m in enumerate(moves):
            s = tuple(m[k] for k in t)
            if s not in paths:
                paths[s] = [j] + paths[t]
                queue.append(s)
    return {t: w + seed + undo(w) for t, w in paths.items()}


def make(opposite=True, mixed=True):
    stab, _ = stabilizer('-')
    target = bytearray(solved)
    for i, label in [(24, 29 if opposite else 24), (36, 38 if mixed else 36)]:
        for p, c in stab:
            target[p[i]] = c.index(label)
    text = realize(target)
    group, first = stabilizer(text)
    require(len(group) == 48 and first == (0,), 'first move action')
    return text


def realize(target):
    """Construct a word with the requested legal edge and centre rows."""
    words = cycles([0, 3, 8, 11]*5)
    words.update(cycles([0, 3, 0, 11]*10))
    words.update(cycles([3, 0, 3, 8]*10))
    row, base = solved, []
    for i in (24, 36, 45):
        sites = orbit(i)
        require(len(sites) == 12, 'piece orbit')
        for k, x in enumerate(sites[:-2]):
            if row[x] == target[x]:
                continue
            w = min((words[x,y,z] for y in sites[k+1:] if row[y] == target[x]
                     for z in sites[k+1:] if y != z), key=len)
            row = play(row, w)
            base.extend(w)
            require(row[x] == target[x], 'cycle orientation')
        if row[sites[-1]] != target[sites[-1]]:
            # An odd centre assignment can be corrected with a repeated colour.
            a,b = sites[-2:]
            x = next(j for j in sites[:-2] if row[j] == row[a])
            w = words[a,b,x]
            row = play(row,w)
            base.extend(w)
    require(play(solved,base)[24:] == target[24:], 'body replay')
    return fmt(base)


if __name__ == '__main__':
    print(make())
