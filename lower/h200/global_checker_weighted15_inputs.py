"""Export the 13-turn prefixes for the bounded 15-turn pilot."""
import argparse
from pathlib import Path
from global_checker_batch_generate import entry
from model import frames, play, moves, allow, require

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('tokens',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
a.output.mkdir(exist_ok=False)
tokens=list(map(int,a.tokens.read_text().split()))
rows=bytearray()
for token in tokens:
    r,w=entry(token,0)
    require(len(w)==13,'prefix length')
    rows.extend(bytes([w[-1]])+play(frames[r],w))
(a.output/'prefix').write_bytes(rows)
(a.output/'tokens').write_text(''.join(f'{t}\n' for t in tokens))
(a.output/'moves').write_bytes(b''.join(moves))
(a.output/'allow').write_bytes(allow)
