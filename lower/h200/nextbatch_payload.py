"""Stage the next candidate batch ranked by pilot miss count."""
import json
from batch_payload import HERE, batch

FAMILIES=tuple(json.loads((HERE/'next-batch.json').read_text()))


def next_batch():
    return batch(FAMILIES,'next-batch-seeds.tar.gz',histogram=True)


if __name__=='__main__':
    args=next_batch()
    print('arguments',len(args),'bytes',sum(len(x)+1 for x in args))
