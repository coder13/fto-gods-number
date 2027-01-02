"""Generate kernel checks linking every packed witness to the legal corner table."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

from global_checker_body_union_refresh import D, ROOT, sha
from global_checker_region_ingest import Region
from model import corner_tree, require

def render():
    region=Region(D/'independent-region')
    # The native corner ranking must match the actual Lean corner table.
    raw=(ROOT/'lean/Fto/CornerRows.lean').read_text()
    columns=re.findall(r'\| (\d+) => 0x([0-9a-f]+)',raw)
    require([int(i) for i,_ in columns]==list(range(24)),'corner columns')
    decoded=[int(v,16).to_bytes(11520,'little') for _,v in columns]
    require([bytes(c) for c in zip(*decoded)]==region.corners==sorted(corner_tree()),
            'Lean corner ordering')
    specs=[
      ('Body6576Union',D/'body6576-splice-union','witnesses.tsv.gz','union_sha256'),
      ('Body6576Bridge',D/'body6576-bridge','witnesses.tsv.gz','witness_sha256'),
      ('Body6576Refresh',D/'body6576-refresh','additional.tsv.gz','additional'),
      ('Body6576Projected',D/'body6576-projected','additional.tsv.gz','additional'),
    ]
    ref=hex(int.from_bytes(bytes(24)+region.bodies[6576],'little'))
    out=[f'''import Fto.Lower.Body6576Union
import Fto.Lower.Body6576Bridge
import Fto.Lower.Body6576Refresh
import Fto.Lower.Body6576Projected
import Fto.CornerRows
import Fto.Fibre
namespace Fto.Sliced.Body6576RankLink
open Fto Fto.Sliced Fto.Fibre
set_option maxHeartbeats 100000000
set_option maxRecDepth 32768
def reference : State := readSite {ref}
''']
    names=[];all_ids=set()
    for ns,folder,file,field in specs:
        meta=json.loads((folder/'report.json').read_text())
        expected=meta['sha256'][field] if field=='additional' else meta[field]
        raw=gzip.decompress((folder/file).read_bytes())
        require(sha(raw)==expected,'source digest')
        rows=sorted(line.split() for line in raw.decode().splitlines())
        ids=[]
        for k,x,w in rows:
            s=bytes.fromhex(x);bi,ci=region.locate(s)
            require(sha(s)==k and bi==6576 and ci not in all_ids,'rank identity')
            all_ids.add(ci);ids.append(ci)
        for offset in range(0,len(ids),16):
            batch=offset//16; chunk=ids[offset:offset+16]
            name=f'{ns.lower()}{batch}';names.append(name)
            packed=hex(int.from_bytes(b''.join(i.to_bytes(2,'little') for i in chunk),'little'))
            src=f'Fto.Sliced.{ns}.batch{batch}'
            bound=f'Fto.Sliced.{ns}.bound{batch}'
            out.append(f'''def rank{name} (i : Fin {src}.count) : Fin 11520 :=
  Fin.ofNat 11520 (({packed} >>> (16*i.val)) % 65536)
def chunk{name} := List.ofFn rank{name}

theorem check{name} : ∀ (i : Fin {src}.count) (j : Site),
    lane {src}.start i.val j =
      join reference (corner (rank{name} i)) j := by decide +kernel

theorem cover{name} (i : Fin {src}.count) :
    within (join reference (corner (rank{name} i))) 23 := by
  rw [← funext (check{name} i)]
  exact {bound} i

theorem covers{name} : ∀ i ∈ chunk{name},
    within (join reference (corner i)) 23 := by
  intro i hi
  obtain ⟨j, hj⟩ := List.mem_ofFn.mp hi
  rw [← hj]
  exact cover{name} j
''')
    require(len(all_ids)==8691,'rank count')
    out.append('def chunks : List (List (Fin 11520)) := ['+',\n  '.join('chunk'+n for n in names)+']\n')
    out.append('''theorem allChunks : ∀ c ∈ chunks, ∀ i ∈ c,
    within (join reference (corner i)) 23 := by
  exact ''' + ''.join('List.forall_mem_cons.mpr ⟨covers'+n+', ' for n in names)
        + '(fun _ h => by simp at h)' + '⟩' * len(names) + '\n')
    out.append('''theorem covered {i : Fin 11520} (h : i ∈ chunks.flatten) :
    within (join reference (corner i)) 23 :=
  (List.forall_mem_flatten.mpr allChunks) i h

/-- A proof for the missing ranks would complete this entire body. -/
theorem family (missing : ∀ i : Fin 11520, i ∉ chunks.flatten →
      within (join reference (corner i)) 23)
    {s : State} (hs : legal s) (hb : sameBase s reference) : within s 23 := by
  classical
  apply Fto.FamilyCertificate.family reference
    (by exact (by decide +kernel : ∀ i, reference i < 60)) _ hs hb
  intro i
  by_cases h : i ∈ chunks.flatten
  · exact covered h
  · exact missing i h

end Fto.Sliced.Body6576RankLink
#print axioms Fto.Sliced.Body6576RankLink.family
''')
    out[0]=out[0].replace('import Fto.Fibre','import Fto.FamilyCertificate')
    return '\n'.join(out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    p.add_argument('--check',action='store_true');a=p.parse_args();s=render()
    if a.check:require(a.output.read_text()==s,'rank link source mismatch')
    else:
        with a.output.open('x') as f:f.write(s)
