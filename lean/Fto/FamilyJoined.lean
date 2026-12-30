import Fto.Family
import Fto.JoinProof11
import Fto.JoinProof15

namespace Fto.Physical.Family
open Projection Fibre

def data : Choice → Join.Index
  | .eleven => Join.J11.index
  | .fifteen => Join.J15.index

theorem verifiedJoin (c : Choice) :
    ∀ r ∈ (data c).reps, ∀ e, (data c).test allTables r e = true := by
  cases c
  · exact Join.J11.verified
  · exact Join.J15.verified

/-- Class-level reachability on a single checkerboard. A tenth move
is available only when its label belongs to this family. -/
def route (c : Choice) (p : Projection.Class) :=
  ∃ j n, (n ≤ 9 ∨ (selected c j = true ∧ n ≤ 10)) ∧ Path n p (target j)

structure Missing (c : Choice) : Prop where
  first : ∀ s, legal s → ¬ route c (canon (false,s)) →
    ∃ g : Symmetry.Index, ∃ u, (data c).first u ∧ Same false u (Symmetry.act g s)
  second : ∀ t, oriented t → ¬ route c (canon (true,t)) → (data c).second t

theorem handle {c : Choice} (h : Missing c) : Direct c := by
  intro s hs hn hg
  have miss : ¬ ∃ b, route c (canon (b,s)) := by
    rintro ⟨b,j,n,hb,hp⟩
    obtain ⟨w,rfl,hw⟩ := realize hp b s rfl
    rcases hb with h9 | ⟨hj,h10⟩
    · exact hn ⟨b,j,trivial,w,h9,hw⟩
    · exact hg ⟨b,j,hj,w,h10,hw⟩
  obtain ⟨g,u,hu,ha⟩ := h.first s hs (fun e => miss ⟨false,e⟩)
  have gen := Symmetry.generated (Symmetry.legal_labels hs) g
  obtain ⟨_,valid,hm,back⟩ := OneSide.normalizeRows combinedRange (route c) hs miss gen
  obtain ⟨e,he⟩ := OneSide.exactEdges ha valid
  have hb := h.second _ ⟨s,hs,gen⟩ (fun f => hm ⟨true,f⟩)
  exact directAll hs (back (Join.Index.correct (verifiedJoin c) u hu e _ ha.1 he hb))

/-- Either family is sufficient. The compatibility of the two lists of
misses, and every associated direct solution, have been checked here. -/
theorem joined32 (c : Choice) (entrances : Missing c) (short : Short c)
    (long : Long c) : upper 32 :=
  family32 c (handle entrances) short long

end Fto.Physical.Family
