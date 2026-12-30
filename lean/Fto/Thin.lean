import Fto.ShellProof
namespace Fto.Shell
open Fto.Algebra
set_option maxHeartbeats 3500000
set_option maxRecDepth 8192
attribute [local irreducible] page
def tails : List (Index × Edge) :=
  ([44,50,52,68,70,76] : List Edge).map (fun e => (0,e)) ++
  ([4,5,7,8,10,11,12,15,19,20,21,24,28,29,30,33,36,40,45,55,56,57,60,63,72,80] :
    List Edge).map (fun e => (11519,e))

theorem tail_size : tails.length = 32 := by decide +kernel

theorem tailCheck : ∀ (b : Bool) (e : Edge),
    let i : Index := if b then 11519 else 0
    (reach i).testBit (addr 10 e) = true ∨ (i,e) ∈ tails := by decide +kernel

theorem flipped : perm 11519 = Algebra.flip := by
  funext i
  exact (by decide +kernel : ∀ j, perm 11519 j = Algebra.flip j) i

def isTail (w : List Shift) : Prop :=
  ∃ p ∈ tails, cWord w = perm p.1 ∧ eWord w = p.2

theorem sparse (valid : ∀ c, checks c = true) (w : List Shift) :
    isTail w ∨ ∃ v : List Shift, v.length ≤ 10 ∧ cWord v = cWord w ∧ eWord v = eWord w := by
  have special (b : Bool) (h : cWord w = perm (if b then 11519 else 0)) :
      isTail w ∨ ∃ v : List Shift, v.length ≤ 10 ∧ cWord v = cWord w ∧ eWord v = eWord w := by
    rcases tailCheck b (eWord w) with he | he
    · right
      rw [h]
      exact witness valid 10 (by decide) _ _ he
    · exact Or.inl ⟨_,he,h,rfl⟩
  by_cases hi : cWord w = id
  · exact special false (hi.trans first.symm)
  by_cases hf : cWord w = Algebra.flip
  · exact special true (hf.trans flipped.symm)
  exact Or.inr (ten valid w hi hf)

theorem back_length (w : List Shift) : (back w).length = w.length := by
  induction w with
  | nil => rfl
  | cons m w ih => simp [back,ih]

theorem via (s : State) {n k : Nat} (hs : within s n) (w : List Shift)
    (h : ∃ v : List Shift, v.length ≤ k ∧ cWord v = cWord w ∧ eWord v = eWord w) :
    within (run s (w.map move)) (n+k) := by
  obtain ⟨v,hlen,hc,he⟩ := h
  rw [← sameRun hc he]
  have h' := hs
  rw [← run_back s v] at h'
  exact prepend h' (by rw [List.length_map,back_length]; omega)
end Fto.Shell
