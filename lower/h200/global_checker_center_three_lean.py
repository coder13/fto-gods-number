"""Generate the kernel-checkable table of all pure center three-cycles."""
import argparse
import json
from pathlib import Path

from family_wave_mixed_incidence_verify import AS, BS
from model import identity, play, require

HERE=Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    require(not a.output.exists(),"fresh output")
    rows=json.loads((HERE/"center_three_cycles.json").read_text())
    table={tuple(r[:3]):r[3] for r in rows}
    triples=[(x,y,z) for sites in (AS,BS) for x in sites for y in sites for z in sites
             if x<y and x<z and y!=z]
    require(len(table)==len(triples)==880 and set(table)==set(triples),"coverage")
    for (x,y,z),w in table.items():
        g=play(identity,[int(c,16) for c in w])
        expected=list(identity);expected[x]=y;expected[y]=z;expected[z]=x
        require(len(w)<=12 and g==bytes(expected),"physical witness")
    blocks=[triples[i:i+20] for i in range(0,len(triples),20)]
    lines=['''import Fto.Lower.LocalMoveRelations

/-! Every oriented three-cycle on either centre palette has a
scramble of length at most twelve fixing every other labelled site.
The finite witness table is checked by the kernel. -/
namespace Fto.Lower.CenterThree
open Fto Fto.LocalMoveRelations

structure Row where
  triple : Site × Site × Site
  scramble : List Move
  deriving DecidableEq

def cycle (t : Site × Site × Site) (i : Site) : Site :=
  if i = t.1 then t.2.1 else if i = t.2.1 then t.2.2
  else if i = t.2.2 then t.1 else i

def Valid (r : Row) : Prop :=
  r.scramble.length ≤ 12 ∧ ∀ i : Site, address r.scramble i = cycle r.triple i

instance (r : Row) : Decidable (Valid r) := inferInstanceAs
  (Decidable (r.scramble.length ≤ 12 ∧ ∀ i : Site, address r.scramble i = cycle r.triple i))

''']
    for j,block in enumerate(blocks):
        lines.append(f"def block{j} : List Row := [\n")
        for n,(x,y,z) in enumerate(block):
            w=", ".join(str(int(c,16)) for c in table[x,y,z])
            lines.append(f"  ⟨({x}, {y}, {z}), [{w}]⟩"+("," if n+1<len(block) else "")+"\n")
        lines.append("]\n\n")
        lines.append(f"""set_option maxHeartbeats 80000000 in
set_option maxRecDepth 10000 in
theorem checked{j} : ∀ r ∈ block{j}, Valid r := by
  decide +kernel

""")
    n=len(blocks)
    lines.append("def blocks : List (List Row) := ["+", ".join(f"block{i}" for i in range(n))+"]\n")
    lines.append("""theorem blocks_valid : ∀ b ∈ blocks, ∀ r ∈ b, Valid r := by
  intro b hb
  simp only [blocks, List.mem_cons, List.not_mem_nil, or_false] at hb
  rcases hb with """)
    lines.append(" | ".join(["rfl"]*(n-1)+["rfl"])+"\n")
    for i in range(n):lines.append(f"  · exact checked{i}\n")
    lines.append("""
def sitesA : List Site := ["""+", ".join(map(str,AS))+"]\n")
    lines.append("def sitesB : List Site := ["+", ".join(map(str,BS))+"]\n")
    lines.append("""
def triples (sites : List Site) : List (Site × Site × Site) :=
  sites.flatMap fun a => sites.flatMap fun b => sites.filterMap fun c =>
    if a < b && a < c && b != c then some (a,b,c) else none

def rows : List Row := blocks.flatten

set_option maxHeartbeats 80000000 in
set_option maxRecDepth 10000 in
theorem enumerates : rows.map Row.triple = triples sitesA ++ triples sitesB := by
  decide +kernel

theorem rows_valid {r : Row} (h : r ∈ rows) : Valid r := by
  obtain ⟨b, hb, hr⟩ := List.mem_flatten.mp h
  exact blocks_valid b hb r hr

/-- Any listed oriented three-cycle has a physical scramble of cost at most 12. -/
theorem three_cycle (t : Site × Site × Site)
    (ht : t ∈ triples sitesA ++ triples sitesB) :
    ∃ w : List Move, w.length ≤ 12 ∧ ∀ i : Site, address w i = cycle t i := by
  rw [← enumerates] at ht
  obtain ⟨r, hr, he⟩ := List.mem_map.mp ht
  have hv := rows_valid hr
  refine ⟨r.scramble, hv.1, ?_⟩
  rw [← he]
  exact hv.2

#print axioms enumerates
#print axioms three_cycle
end Fto.Lower.CenterThree
""")
    a.output.write_text("".join(lines))


if __name__=="__main__":main()
