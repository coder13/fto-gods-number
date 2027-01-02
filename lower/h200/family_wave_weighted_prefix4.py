"""Export ten-turn prefixes for a four-turn suffix search."""
import argparse
from pathlib import Path
from global_checker_batch_generate import entry
from model import frames,play,moves,allow,require
p=argparse.ArgumentParser()
p.add_argument('tokens',type=Path);p.add_argument('out',type=Path)
a=p.parse_args();a.out.mkdir(exist_ok=False)
tokens=list(map(int,a.tokens.read_text().split()));out=bytearray()
for token in tokens:
 r,w=entry(token,0);prefix=w[:10]
 require(len(prefix)==10,'prefix depth')
 out.extend(bytes([prefix[-1]])+play(frames[r],prefix))
(a.out/'prefix').write_bytes(out);(a.out/'tokens').write_text(''.join(f'{t}\n' for t in tokens))
(a.out/'moves').write_bytes(b''.join(moves));(a.out/'allow').write_bytes(allow)
