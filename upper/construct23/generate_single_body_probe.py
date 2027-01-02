import json,re
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
text=(root/'lean/Fto/Symmetry.lean').read_text()
def rows(a,b):
 return [(int(x,16).to_bytes(60,'little'),int(y,16).to_bytes(60,'little'))
         for x,y in re.findall(r'⟨0x([0-9a-f]+), 0x([0-9a-f]+),',text.split(a,1)[1].split(b,1)[0])]
rs=rows('private def rotations : Array Row := #[','private def relabelings')
cs=rows('private def relabelings : Array Row := #[','private def rRow')
x=bytes.fromhex(json.loads((root/'lower/h200/center-fibers-audit/short-anchor-survey.json').read_text())['slices'][0]['example']['state'])
codes=[]
for rp,_ in rs:
 for cp,cc in cs:
  n=0
  for i in [24,25,28,30,34,29,47]: n=64*n+cc[x[cp[rp[i]]]]
  codes.append(n)
assert len(set(codes))==576
(here/'SingleBodyProbeData.lean').write_text('''import Fto.Symmetry
namespace Fto.Construct23.SingleBodyProbe
set_option maxRecDepth 100000
def codes : List Nat := ['''+','.join(map(str,codes))+''']
end Fto.Construct23.SingleBodyProbe
''')
