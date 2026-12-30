import Fto.EdgeLayout
import Fto.EdgeSites
import Fto.UnshuffleData

namespace Fto.Physical.ProductGraph.EdgeClosure
open Projection EdgeLayout Unshuffle
open EdgeSites (tp site flat)

/-- Include the cyclic offset of every triple while transporting a
permutation. The encoder subsequently forgets just those four offsets. -/
abbrev Raw := Fin 220 × Choice3 × Fin 84 × Choice3 × Fin 20 × Choice3 × Choice3

def all : Layout 12 Raw :=
  put twelve (by decide) (triple (tp 0))
    (put nine (by decide) (triple (tp 1))
      (put six (by decide) (triple (tp 2)) (triple (tp 3))))

theorem reference : all.flat = flat := funext (by decide +kernel : ∀ i, all.flat i = flat i)

def read (s : State) : Row 12 := fun i => s (site i)
def odd (s : State) := Signed flat (read s) true

theorem start : odd solved := by
  obtain ⟨w,h,e⟩ := EdgeSites.solve
  have ok := byWord flat w
  rw [h] at ok
  unfold odd
  rw [show read solved = flat ∘ EdgeLayout.apply w from funext e]
  exact ok

theorem turn {s : State} (h : odd s) {m : Move} (hm : m = 0 ∨ m = 3) :
    odd (step s m) := by
  obtain ⟨w,h0,t⟩ := EdgeSites.turn m hm
  have ok := h.chain (byWord (read s) w)
  rw [h0] at ok
  unfold odd
  rw [show read (step s m) = read s ∘ EdgeLayout.apply w from
    funext (fun i => congrArg s (t i))]
  exact ok

theorem frame {s : State} (h : odd s) (k : Gen) : odd (act k s) := by
  obtain ⟨p,c,hp,t⟩ := EdgeSites.frame k
  let f := Orbit.col (gen k)
  have hc := byWord flat c
  have eq : f ∘ flat = flat ∘ EdgeLayout.apply c := funext fun i => (t i).2
  rw [← eq] at hc
  have ok := (hc.chain (h.map f)).chain (byWord (f ∘ read s) p)
  rw [hp,show (((c.length % 2 == 1) ^^ true) ^^ (c.length % 2 == 1)) = true
    by cases (c.length % 2 == 1) <;> rfl] at ok
  unfold odd
  rw [show read (act k s) = (f ∘ read s) ∘ EdgeLayout.apply p from
    funext (fun i => congrArg f (congrArg s (t i).1))]
  exact ok

theorem smallRow {s : State} (h : odd s) (i : Fin 12) : read s i < 60 := by
  suffices ∀ {x : Row 12} {a}, Signed flat x a → ∀ j, x j < 60 from this h i
  intro x a q
  induction q with
  | start => exact fun _ => EdgeSites.small _ _
  | next _ _ ih => exact fun _ => ih _

theorem contains {s : State} (h : odd s) : ∃ c, all.draw c = read s ∧ all.sign c = true := by
  apply all.close
  rw [reference]
  exact h

/-- Conjugating the slot and piece permutations can change their
parities individually. Their combined parity is always even. -/
theorem checked {e : E → State} (rep : ∀ i, odd (e i))
    (cover : ∀ s, odd s → ∃ i, Match (e i) s) : EdgeChecks e :=
  ⟨cover solved start, fun i k => cover _ (frame (rep i) k),
    fun i _ hm => cover _ (turn (rep i) hm)⟩

end Fto.Physical.ProductGraph.EdgeClosure
