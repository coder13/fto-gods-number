import Fto.Combined
import Fto.MultiAnchor
import Fto.RemainingBound

namespace Fto.Physical.KeyBatch.Combined
open Algebra Coverage

theorem duo (db : NineTest.Complete NineRoutes.db) {t : TwoAnchor.Duo}
    (ok : t.ok = true) : ∀ x ∈ t.main.entries, solves x := by
  intro x hx
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp hx
  exact TwoAnchor.Duo.sound db ok i

theorem pack (db : NineTest.Complete NineRoutes.db) {t : MultiAnchor.Pack}
    (ok : t.ok = true) : ∀ x ∈ t.main.entries, solves x := by
  intro x hx
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp hx
  exact MultiAnchor.Pack.sound db ok i

structure Verified where
  group : Group
  proof : NineTest.Complete NineRoutes.db → ∀ x ∈ group.selected, solves x

theorem solved (db : NineTest.Complete NineRoutes.db) (vs : List Verified) :
    ∀ x ∈ entries (vs.map Verified.group), solves x := by
  intro x hx
  obtain ⟨g,hg,hx⟩ := List.mem_flatMap.mp hx
  obtain ⟨v,_,rfl⟩ := List.mem_map.mp hg
  exact v.proof db x hx

end Fto.Physical.KeyBatch.Combined
