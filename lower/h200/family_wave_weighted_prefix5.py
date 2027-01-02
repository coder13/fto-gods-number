"""Sample frozen nine-turn prefixes for a five-turn suffix experiment."""
import argparse,random
from pathlib import Path
from global_checker_batch_generate import entry
from model import frames,play,moves,allow,require
p=argparse.ArgumentParser()
p.add_argument('tokens',type=Path);p.add_argument('out',type=Path)
p.add_argument('--sample',type=int,default=256)
a=p.parse_args();a.out.mkdir(exist_ok=False)
tokens=list(map(int,a.tokens.read_text().split()))
require(0<a.sample<=len(tokens),'sample size')
tokens=[tokens[i] for i in sorted(random.Random(63121).sample(range(len(tokens)),a.sample))]
out=bytearray()
for token in tokens:
 r,w=entry(token,0);prefix=w[:9];require(len(prefix)==9,'prefix depth')
 out.extend(bytes([prefix[-1]])+play(frames[r],prefix))
(a.out/'prefix').write_bytes(out);(a.out/'tokens').write_text(''.join(f'{t}\n' for t in tokens))
(a.out/'moves').write_bytes(b''.join(moves));(a.out/'allow').write_bytes(allow)
