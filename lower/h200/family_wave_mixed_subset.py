"""Extract the exact evenly spaced frozen inputs used in the mixed test."""
from pathlib import Path
import argparse
from struct import unpack_from, pack

p=argparse.ArgumentParser()
p.add_argument('source',type=Path)
p.add_argument('destination',type=Path)
p.add_argument('--samples',type=int,default=1024)
a=p.parse_args()
a.destination.mkdir(parents=True,exist_ok=False)
for key in (304980,328935,262063,44438):
    name=f'g{key}.right'
    raw=(a.source/name).read_bytes()
    if len(raw)%8 or len(raw)//8<a.samples or a.samples<2:raise ValueError(name)
    n=len(raw)//8
    out=b''.join(raw[8*(i*(n-1)//(a.samples-1)):8*(i*(n-1)//(a.samples-1))+8]
                 for i in range(a.samples))
    (a.destination/name).write_bytes(out)
