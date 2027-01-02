"""Compose short native move sequences for repeated witness reconstruction."""
from functools import lru_cache
from operator import itemgetter

from model import moves

@lru_cache(maxsize=4096)
def gather(a,b,c):
    p,q,r=moves[a],moves[b],moves[c]
    return itemgetter(*(p[q[i]] for i in r))

def play_chunks(state, path):
    path=tuple(path)
    stop=len(path)-len(path)%3
    for i in range(0,stop,3):
        state=bytes(gather(*path[i:i+3])(state))
    for m in path[stop:]:
        state=bytes(itemgetter(*moves[m])(state))
    return state

