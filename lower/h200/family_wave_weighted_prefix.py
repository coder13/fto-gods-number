"""Export the 11-turn prefixes of the frozen short-entry tokens."""
import argparse
from pathlib import Path
from global_checker_batch_generate import entry
from family_wave_mixed_paired import entries
from model import frames,play,moves,allow,require
p=argparse.ArgumentParser()
p.add_argument('receipts',type=Path);p.add_argument('out',type=Path)
a=p.parse_args();a.out.mkdir(exist_ok=False)
tokens=sorted({int(z) for line in a.receipts.read_text().splitlines()
               for z in (line.split()[0],line.split()[2])})
rows=[]
for token in tokens:
 r,w=entry(token,0)
 prefix=w[:-2]
 require(len(prefix)==11,'prefix depth')
 rows.append(bytes([w[-3]])+play(frames[r],prefix))
(a.out/'prefix').write_bytes(b''.join(rows))
(a.out/'tokens').write_text(''.join(str(t)+'\n' for t in tokens))
(a.out/'moves').write_bytes(b''.join(moves));(a.out/'allow').write_bytes(allow)
