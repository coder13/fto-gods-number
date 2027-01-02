"""Exact inverse-action index for a small inventory of canonical bodies.

Each lookup returns all (source, transporter) pairs, including stabilizers.
The transporter maps the queried body to the stored canonical body.
"""
from collections import defaultdict


class BodyIndex:
    def __init__(self, bodies, actions):
        self.actions = actions
        self.entries = defaultdict(list)
        for source, body in sorted(bodies.items()):
            if len(body) != 36:
                raise ValueError("body size")
            for g, (p, c) in enumerate(actions):
                ip = [0] * 60
                for i, x in enumerate(p):
                    ip[x] = i
                ic = [0] * 60
                for i, x in enumerate(c[:60]):
                    ic[x] = i
                raw = bytes(body[ip[j] - 24] for j in range(24, 60)).translate(bytes(ic) + bytes(range(60, 256)))
                if bytes(raw[j - 24] for j in p[24:]).translate(c) != body:
                    raise ValueError("invalid inverse body action")
                self.entries[raw].append((source, g))

    def find(self, body):
        return self.entries.get(body, ())
