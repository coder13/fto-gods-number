import Fto.KeyBatch

namespace Fto.Physical.KeyBatch
open Sliced Algebra Coverage

structure Twin where
  main : Page
  frames : Nat
  pairs : List Nat
  marked : Nat

namespace Twin

def alt (t : Twin) : Page := { t.main with frames := t.frames, pairs := t.pairs }

/-- A mismatch at either corner sticker sets the whole lane to 255. -/
def diff (n : Nat) (a b : Rows) (f : Tip → Tip) : List (Fin 3 × Tip) → Nat
  | [] => 0
  | (r,j) :: js =>
    choose (diff n a b f js) (ones n * 255)
      (mask n (a (tipSite r j).val ^^^ b (tipSite r (f j)).val) 0)

def corners := [(0 : Fin 3),1].flatMap fun r => (List.finRange 12).map fun j => (r,j)

def ok (t : Twin) : Bool :=
  let d := fun f => diff t.main.count t.main.batch.start t.alt.batch.start f corners
  t.alt.goodAt 12 && ((t.marked &&& d id &&& d Algebra.flip) == t.marked)

private theorem noDiff {n i : Nat} (hi : i < n) (a b : Rows) (f : Tip → Tip)
    (eq : ∀ r j, lane a i (tipSite r j) = lane b i (tipSite r (f j)))
    (js : List (Fin 3 × Tip)) : byte (diff n a b f js) i = 0 := by
  induction js with
  | nil => simp [diff,byte]
  | cons j js ih =>
    rw [diff, byte_choose hi (by decide), byte_xor]
    unfold lane at eq
    rw [eq, Nat.xor_self, ite_eq_left rfl, ih]

private theorem anchorAt (p : Page) (h : p.goodAt 12 = true) (i : Fin p.count) :
    ∃ a : Block, run (keyState p.ring (p.key i)) (turns a) = lane p.batch.start i.val ∧
      within (run (keyState p.ring (p.key i)) (turns a)) 12 := by
  obtain ⟨a,ha⟩ := replayA i.isLt p.start p.pairs
  rw [p.beginAt] at ha
  refine ⟨a, ha, ?_⟩
  rw [ha]
  simp only [Page.goodAt,Bool.and_eq_true,decide_eq_true_eq] at h
  exact weaken (replayBound p.batch h.2 i) h.1

theorem allShifts {t : Twin} (h : t.ok = true) (hm : t.main.goodAt 12 = true)
    (i : Fin t.main.count) (hit : byte t.marked i.val ≠ 0) (w : Block) :
    within (run (keyState t.main.ring (t.main.key i)) (turns w)) 22 := by
  simp only [ok,Bool.and_eq_true,beq_iff_eq] at h
  obtain ⟨u,hu,su⟩ := anchorAt t.main hm i
  obtain ⟨v,hv,sv⟩ := anchorAt t.alt h.1 i
  apply HA.twoAnchors _ u v _ su sv w
  have mismatch := congrArg (fun x => byte x i.val) h.2
  simp only [byte_and] at mismatch
  change run (keyState t.main.ring (t.main.key i)) (turns v) = _ at hv
  have same (f : Tip → Tip) (e : ∀ j, cWord u j = cWord v (f j)) :
      byte (diff t.main.count t.main.batch.start t.alt.batch.start f corners) i.val = 0 := by
    apply noDiff i.isLt
    intro r j
    rw [← hu, ← hv, turns, turns, tips, tips, e]
  intro pair
  apply hit
  rw [← mismatch]
  rcases pair with eq | eq
  · rw [same id (fun j => congrFun eq j), Nat.and_zero, Nat.zero_and]
  · rw [same Algebra.flip (fun j => (congrFun eq j).trans (c_flip v j).symm), Nat.and_zero]

end Twin
end Fto.Physical.KeyBatch
