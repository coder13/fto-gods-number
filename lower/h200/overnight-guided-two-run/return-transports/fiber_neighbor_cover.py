"""Minimum source-fiber cover for the <=2-move center projection.

Each candidate covers at most two targets. The resulting set-cover problem
is an edge-cover problem, solved by maximum matching in a general graph.
"""
from collections import Counter, defaultdict, deque
from pathlib import Path
import json, struct, time

root = Path(__file__).resolve().parent
started = time.monotonic()
words = json.loads((root/"fiber-words-two.json").read_text())
routes = list(struct.iter_unpack("<QH", (root/"fiber-neighbors-two.bin").read_bytes()))
n, width = 864, len(words)
assert width == 225 and len(routes) == n*width
members = defaultdict(dict)
for i, (key, gi) in enumerate(routes):
    target, word = divmod(i, width)
    old = members[key].get(target)
    if old is None or len(words[word]) < len(words[old[0]]):
        members[key][target] = word, gi
assert max(map(len, members.values())) == 2
edge_source = {}
target_source = [None] * n
for key, targets in members.items():
    for t, (w, g) in targets.items():
        choice = len(words[w]), key, w, g
        if target_source[t] is None or choice < target_source[t]:
            target_source[t] = choice
    if len(targets) == 2:
        a, b = sorted(targets)
        cost = sum(len(words[targets[t][0]]) for t in (a, b)), key
        if (a, b) not in edge_source or cost < edge_source[a, b]:
            edge_source[a, b] = cost
assert all(x is not None for x in target_source)
graph = [set() for _ in range(n)]
for a, b in edge_source:
    graph[a].add(b)
    graph[b].add(a)
graph = [sorted(row) for row in graph]

# Edmonds' alternating-tree algorithm with blossom contraction.
match = [-1] * n
def augment(root):
    parent = [-1] * n
    base = list(range(n))
    used = [False] * n
    used[root] = True
    q = deque([root])
    def lca(a, b):
        seen = [False] * n
        while True:
            a = base[a]
            seen[a] = True
            if match[a] == -1:
                break
            a = parent[match[a]]
        while True:
            b = base[b]
            if seen[b]:
                return b
            b = parent[match[b]]
    def mark_path(v, b, child, blossom):
        while base[v] != b:
            blossom[base[v]] = blossom[base[match[v]]] = True
            parent[v] = child
            child = match[v]
            v = parent[match[v]]
    while q:
        v = q.popleft()
        for u in graph[v]:
            if base[v] == base[u] or match[v] == u:
                continue
            if u == root or (match[u] != -1 and parent[match[u]] != -1):
                b = lca(v, u)
                blossom = [False] * n
                mark_path(v, b, u, blossom)
                mark_path(u, b, v, blossom)
                for i in range(n):
                    if blossom[base[i]]:
                        base[i] = b
                        if not used[i]:
                            used[i] = True
                            q.append(i)
            elif parent[u] == -1:
                parent[u] = v
                if match[u] == -1:
                    while u != -1:
                        p = parent[u]
                        next_u = match[p] if p != -1 else -1
                        match[u] = p
                        if p != -1:
                            match[p] = u
                        u = next_u
                    return True
                u = match[u]
                used[u] = True
                q.append(u)
    return False

for v in range(n):
    if match[v] == -1:
        augment(v)
assert all(u == -1 or (match[u] == v and u in graph[v]) for v, u in enumerate(match))
pairs = [(v, u) for v, u in enumerate(match) if v < u]
seen, components = set(), []
for v in range(n):
    if v in seen:
        continue
    seen.add(v)
    comp = [v]
    for a in comp:
        for b in graph[a]:
            if b not in seen:
                seen.add(b)
                comp.append(b)
    components.append(comp)
component_upper = sum(len(c)//2 for c in components)
assert len(pairs) == component_upper, "Need a stronger optimality certificate"

assignment = {}
for a, b in pairs:
    key = edge_source[a, b][1]
    for t in (a, b):
        w, g = members[key][t]
        assignment[t] = key, w, g
for t, choice in enumerate(target_source):
    if t not in assignment:
        _, key, w, g = choice
        assignment[t] = key, w, g
assert len({key for key, _, _ in assignment.values()}) == n-len(pairs)
with (root/"fiber-two-move-cover.tsv").open("w") as f:
    for t, (key, w, g) in sorted(assignment.items()):
        f.write(f"{t}\t{key}\t{w}\t{g}\n")
out = dict(scope="Center-pair fibers only. Source fibers must independently be "
                 "solved within 21 moves. Edges and corners are unrestricted.",
           targets=n, projected_words=width, routes=len(routes),
           source_orbits=len(members),
           source_target_degree_histogram=dict(Counter(map(len, members.values()))),
           distinct_pair_edges=len(edge_source),
           component_size_histogram=dict(Counter(map(len, components))),
           isolated_targets=sum(not x for x in graph),
           matching_pairs=len(pairs), component_matching_upper_bound=component_upper,
           minimum_source_fibers=n-len(pairs),
           assigned_tail_cost_histogram=dict(Counter(len(words[w]) for _, w, _ in assignment.values())),
           seconds=time.monotonic()-started)
(root/"fiber-two-move-cover.json").write_text(json.dumps(out, indent=2)+"\n")
print(json.dumps(out), flush=True)
