"""Optimistic throughput requirement using the published held-out panel rate."""
from fractions import Fraction
from decimal import Decimal,localcontext
import json
from pathlib import Path

positions_mod_rot=31408133379194880000000
orbits=654336112126691174304
block=933120
panel_orbits=126629346228480
panel_seconds=Fraction(2168,100)
rate=Fraction(panel_orbits,block)/panel_seconds
seconds=720*3600
required=Fraction(orbits,block*seconds)
def decimal(x):
 with localcontext() as c:
  c.prec=20
  return str(Decimal(x.numerator)/Decimal(x.denominator))
out=dict(position_orbits=orbits,positions_mod_rotations=positions_mod_rot,
         block_size=block,measured_equivalent_blocks_per_second=decimal(rate),
         required_equivalent_blocks_per_second=decimal(required),
         required_speedup=decimal(required/rate),
         ideal_hours_at_panel_rate=decimal(Fraction(orbits,block*3600)/rate),
         ideal_fraction_in_720_hours=decimal(rate*seconds*block/orbits),
         scope='Linear extrapolation of selected held-out panel distinct full-symmetry orbits. '
               'Assumes every future equivalent block is new and ignores uncovered exceptions, '
               'formal integration and additional setup. This is not a global throughput measurement.')
print(json.dumps(out,indent=2))
