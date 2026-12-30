import Fto.Shell
namespace Fto.Shell
open Fto.Algebra
set_option maxHeartbeats 80000000
set_option maxRecDepth 8192

def addr (d : Nat) (e : Edge) := 81*d+e.val
def correctDelta (m : Shift) (δ bits : Nat) (d : Fin 11) (e : Edge) : Prop :=
  let j := addr (d.val+1) e
  δ ≤ j → bits.testBit (j-δ) = true → j-δ = addr d.val (shift (undo m) e)

instance (m : Shift) (δ bits : Nat) (d : Fin 11) (e : Edge) :
    Decidable (correctDelta m δ bits d e) := by unfold correctDelta; infer_instance

theorem delta : ∀ (m : Shift) (d : Fin 11) (e : Edge),
    correctDelta m (up m) (mask m.val) d e ∧
    correctDelta m (down m) (mask m.val ^^^ (2^891-1)) d e := by decide +kernel

theorem unshift : ∀ m e, shift m (shift (undo m) e) = e := by decide +kernel
theorem unturn : ∀ m i, turn m (turn (undo m) i) = i := by decide +kernel
theorem first : perm 0 = id := by funext i; exact (by decide +kernel : ∀ j, perm 0 j = j) i

theorem bitStep {r : Nat} {m : Shift} {e : Edge} {d : Fin 11}
    (h : (forward m r).testBit (addr (d.val+1) e) = true) :
    r.testBit (addr d.val (shift (undo m) e)) = true := by
  simp only [forward,Nat.testBit_or,Nat.testBit_shiftLeft,Nat.testBit_and,
    Bool.or_eq_true,Bool.and_eq_true,decide_eq_true_eq] at h
  obtain ⟨le,hx,hy⟩ | ⟨le,hx,hy⟩ := h
  · rwa [(delta m d e).1 le hy] at hx
  · rwa [(delta m d e).2 le hy] at hx

theorem gatherBit (c : Index) (ms : List Shift) (j : Nat)
    (h : (gather c ms).testBit j = true) :
    (start c).testBit j = true ∨
      ∃ m, (forward m (shells (prev c m))).testBit j = true := by
  induction ms with
  | nil => exact Or.inl h
  | cons m ms ih =>
    rw [gather,Nat.testBit_or,Bool.or_eq_true] at h
    exact h.elim (fun p => Or.inr ⟨m,p⟩) ih

theorem baseBit (c : Index) (d : Fin 12) (e : Edge)
    (h : (start c).testBit (addr d.val e) = true) : c = 0 ∧ e = 0 := by
  unfold start at h
  split at h
  · rename_i he
    refine ⟨Fin.ext he,?_⟩
    exact (by decide +kernel : ∀ (d : Fin 12) (e : Edge),
      ((2^972-1)/(2^81-1) : Nat).testBit (addr d.val e) = true → e = 0) d e h
  · simp at h

theorem zeroStep : ∀ (m : Shift) (e : Edge),
    (forward m (2^891-1)).testBit (addr 0 e) = false := by decide +kernel

theorem noPred (m : Shift) (e : Edge) (r : Nat) :
    (forward m r).testBit (addr 0 e) = false := by
  have h := zeroStep m e
  have subset : r &&& (2^891 - 1) &&& mask m.val = r &&& mask m.val := by
    rw [Nat.and_assoc]
    rw [(by decide +kernel : ∀ m : Shift, (2^891 - 1) &&& mask m.val = mask m.val) m]
  have subset' : r &&& (2^891 - 1) &&& (mask m.val ^^^ (2^891 - 1)) =
      r &&& (mask m.val ^^^ (2^891 - 1)) := by
    rw [Nat.and_assoc]
    rw [(by decide +kernel : ∀ m : Shift, (2^891 - 1) &&& (mask m.val ^^^ (2^891 - 1)) =
      mask m.val ^^^ (2^891 - 1)) m]
  unfold forward at *
  rw [← subset,← subset']
  simp only [Nat.testBit_or,Nat.testBit_shiftLeft,Nat.testBit_and] at *
  revert h
  generalize (2^891 - 1 : Nat).testBit _ = a
  generalize (2^891 - 1 : Nat).testBit _ = b
  grind
end Fto.Shell

namespace Fto.Shell
open Fto.Algebra
set_option maxHeartbeats 3000000
set_option maxRecDepth 8192
attribute [local irreducible] page
variable (valid : ∀ c, checks c = true)
include valid
theorem cornerPrev (c : Index) (m : Shift) (i : Tip) :
    turn m (perm (prev c m) i) = perm c i := by
  have h := valid c
  unfold checks at h
  rw [Bool.and_eq_true, Bool.and_eq_true, decide_eq_true_eq] at h
  exact h.1.1 m i

theorem represented (w : List Shift) : ∃ c, perm c = cWord w := by
  induction w with
  | nil => exact ⟨0,first⟩
  | cons m w ih =>
    obtain ⟨c,hc⟩ := ih
    refine ⟨prev c (undo m),?_⟩
    funext i
    change perm _ i = turn m (cWord w i)
    rw [← hc,← cornerPrev valid c (undo m) i, unturn]

theorem exit (c : Index) (e : Edge) (d : Nat) (hd : d < 12)
    (hit : (reach c).testBit (addr d e) = true) :
    (c = 0 ∧ e = 0) ∨ ∃ m, (forward m (shells (prev c m))).testBit (addr d e) = true := by
  have h := valid c
  unfold checks at h
  rw [Bool.and_eq_true, Bool.and_eq_true, beq_iff_eq] at h
  have g := congrArg (fun n : Nat => n.testBit (addr d e)) h.1.2
  simp only [Nat.testBit_and,hit,Bool.true_and] at g
  exact (gatherBit c allMoves (addr d e) g).imp_left (baseBit c ⟨d,hd⟩ e)

theorem witness (d : Nat) (hd : d < 12) (c : Index) (e : Edge)
    (hit : (reach c).testBit (addr d e) = true) :
    ∃ w : List Shift, w.length ≤ d ∧ cWord w = perm c ∧ eWord w = e := by
  induction d generalizing c e with
  | zero =>
    rcases exit valid c e _ hd hit with ⟨rfl,rfl⟩ | ⟨m,h⟩
    · exact ⟨[],by decide,first.symm,rfl⟩
    · rw [noPred] at h
      exact Bool.noConfusion h
  | succ n ih =>
    rcases exit valid c e _ hd hit with ⟨rfl,rfl⟩ | ⟨m,h⟩
    · exact ⟨[],Nat.zero_le _,first.symm,rfl⟩
    have sub := bitStep (d:=⟨n,by omega⟩) (m:=m) (r:=shells (prev c m)) (e:=e) h
    have hr : (reach (prev c m)).testBit (addr n (shift (undo m) e)) = true := by
      rw [reach,Nat.testBit_or,Bool.or_eq_true]
      exact Or.inl sub
    obtain ⟨v,hv,hc,he⟩ := ih (by omega) _ _ hr
    refine ⟨m::v,Nat.succ_le_succ hv,?_,?_⟩
    · rw [cWord,hc]
      exact funext (cornerPrev valid c m)
    · rw [eWord,he,unshift]

theorem eleven (w : List Shift) :
    ∃ v : List Shift, v.length ≤ 11 ∧ cWord v = cWord w ∧ eWord v = eWord w := by
  obtain ⟨c,hc⟩ := represented valid w
  rw [← hc]
  apply witness valid 11 (by decide)
  rw [reach,Nat.testBit_or,Bool.or_eq_true]
  exact Or.inr ((by decide +kernel : ∀ e : Edge,
    (((2^81-1) <<< 891) : Nat).testBit (addr 11 e) = true) _)

theorem ten : Short := by
  intro w hid hf
  obtain ⟨c,hc⟩ := represented valid w
  have h := valid c
  unfold checks at h
  rw [Bool.and_eq_true, Bool.or_eq_true, Bool.or_eq_true] at h
  simp only [beq_iff_eq] at h
  have full : shells c >>> 810 = 2^81-1 := by
    rcases h.2 with (h|h)|h
    · exfalso
      apply hid
      rw [← hc,perm,h]
      exact (by funext i; exact (by decide +kernel : ∀ j, lookup 0xba9876543210 j = j) i)
    · exfalso
      apply hf
      rw [← hc,perm,h]
      rfl
    · exact h
  rw [← hc]
  apply witness valid 10 (by decide)
  rw [reach,Nat.testBit_or,Bool.or_eq_true]
  left
  have hb := congrArg (fun k : Nat => k.testBit (eWord w).val) full
  simp only [Nat.testBit_shiftRight] at hb
  exact hb.trans ((by decide +kernel : ∀ e : Edge, (2^81-1 : Nat).testBit e.val = true) _)
end Fto.Shell
