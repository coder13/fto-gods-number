"""Audit the order-six extension trial. Uncovered rows are always unknown."""
from collections import Counter
from hashlib import sha256
import json

from extend23 import FIXTURE,order_six,read_bank,search,raw_input,representative,read_parents
from model import require
from corner_layers import layers
from palette_check import proof


def trial():
    parents=list(order_six())
    dist=layers()
    first,_,initial=search(parents)
    bank=list(read_bank(FIXTURE/'six-bank.tsv'))
    aligned=[(i,c) for i,c in enumerate(initial) if dist[c.x[:24]]==0]
    require([(str(i),c.u) for i,c in aligned]==list(read_parents(FIXTURE/'aligned.tsv')),
            'changed aligned paths')
    keys=[representative(x)[0] for x,w in bank]
    require(len(keys)==len(set(keys)) and set(keys)<={c.key for c in initial},
            'duplicate or unrelated CPU solution')
    require([i for i,c in aligned]==[538,544,547,597,601] and
            keys[-5:]==[c.key for i,c in aligned] and
            [len(w) for x,w in bank[-5:]]==[23,22,23,21,23],'aligned trial')
    final,closed,pending=search(parents,bank)
    before={c.key for c in initial}
    after={c.key for c in pending}
    require(after<=before,'coverage went backwards')
    def by_layer(rows):
        count=Counter(dist[c.x[:24]] for c in rows)
        return [count[i] for i in range(7)]
    rows={c.x:w for c,w in closed}
    return dict(first=first,initial_by_corner_distance=by_layer(initial),
                queue_sha256=sha256(''.join(raw_input(c)+'\n' for c in initial).encode()).hexdigest(),
                bank_words=len(bank),final=final,pending_by_corner_distance=by_layer(pending),
                distinct_checked_endpoints=len(rows),proofs=proof(rows))


if __name__=='__main__':
    print(json.dumps(trial(),indent=2))
