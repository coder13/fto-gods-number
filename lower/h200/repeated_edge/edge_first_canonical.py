"""Exact full-state canonicalization with cached edge minimizers.

The project key orders edges, centres, then corners. Only actions attaining
the minimum edge image can attain the minimum full key.
"""
from functools import lru_cache
from pooled_two_turn_closure import ACTIONS, corner_key, body_keys

class EdgeFirst:
    def __init__(self, actions=ACTIONS, cache_size=32768):
        self.actions = tuple(actions)
        self.edge_images = tuple((tuple(j-24 for j in p[24:36]), c)
                                 for p,c in self.actions)
        self.centre_images = tuple((tuple(j-36 for j in p[36:]), c)
                                   for p,c in self.actions)
        self.min_edge = lru_cache(maxsize=cache_size)(self._min_edge)

    def _min_edge(self, edge):
        if len(edge) != 12:
            raise ValueError('edge length')
        images = [bytes(edge[j] for j in indices).translate(c)
                  for indices,c in self.edge_images]
        low = min(images)
        return low, tuple(i for i,v in enumerate(images) if v == low)

    def key(self, state):
        if len(state) != 60:
            raise ValueError('state length')
        edge,ties = self.min_edge(state[24:36])
        centres = state[36:]
        images = [bytes(centres[j] for j in self.centre_images[i][0])
                  .translate(self.centre_images[i][1]) for i in ties]
        low = min(images)
        winners = [i for i,v in zip(ties,images) if v == low]
        corner,mass,transporter = corner_key(state[:24], winners, self.actions)
        return edge+low+corner, mass, transporter

def reference(state, actions=ACTIONS):
    body,ties = body_keys(state[24:], actions)
    corner,mass,transporter = corner_key(state[:24], ties, actions)
    return body+corner, mass, transporter


class BodyCached(EdgeFirst):
    """Also reuse centre minimizers across corners of the same body."""
    def __init__(self, actions=ACTIONS, cache_size=32768):
        super().__init__(actions, cache_size)
        self.min_body = lru_cache(maxsize=cache_size)(self._min_body)

    def _min_body(self, body):
        if len(body) != 36:
            raise ValueError('body length')
        edge, ties = self.min_edge(body[:12])
        centres = body[12:]
        images = [bytes(centres[j] for j in self.centre_images[i][0])
                  .translate(self.centre_images[i][1]) for i in ties]
        low = min(images)
        return edge + low, tuple(i for i,v in zip(ties,images) if v == low)

    def key(self, state):
        if len(state) != 60:
            raise ValueError('state length')
        body, ties = self.min_body(state[24:])
        corner, mass, transporter = corner_key(state[:24], ties, self.actions)
        return body+corner, mass, transporter
