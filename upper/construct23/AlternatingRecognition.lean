import BOrbitForest

/-! Exact recognition of charged A/B/A runs on a legal physical state.
    Each key retains its labelled corner permutation and edge trits. -/
namespace Fto.Construct23.AlternatingRecognition
noncomputable section
open Fto Fto.Algebra Fto.Construct23.FullBPhysical
open Fto.Construct23.CheckerSideSwap Fto.Construct23.BOrbitForest
open Fto.Construct23.ArrivalUnion

abbrev Key := Shell.Index × Edge

def onA (m : Move) : Prop := ∃ i : Shift, move i = m

private theorem liftA (w : List Move) (hw : ∀ m ∈ w, onA m) :
    ∃ u : List Shift, u.map move = w := by
  induction w with
  | nil => exact ⟨[],rfl⟩
  | cons m w ih =>
    obtain ⟨i,hi⟩ := hw m (by simp)
    obtain ⟨u,hu⟩ := ih (fun j hj => hw j (by simp [hj]))
    exact ⟨i :: u,by simp only [List.map_cons,hi,hu]⟩

def atA (s : State) (z : Key) := run s ((wordAt z.1 z.2).map move)

def radiusA (s t : State) (d : Nat) : Prop :=
  ∃ w : List Move, (∀ m ∈ w, onA m) ∧ w.length ≤ d ∧ run s w = t

/-- No completeness assumption about a precomputed distance table is needed. -/
theorem radiusA_keys (s t : State) (d : Nat) :
    radiusA s t d ↔ ∃ z : Key, shortKey d z ∧ atA s z = t := by
  constructor
  · rintro ⟨w,hw,hd,he⟩
    obtain ⟨u,hu⟩ := liftA w hw
    obtain ⟨c,hc⟩ := Shell.represented HA.valid u
    have hl := congrArg List.length hu
    simp only [List.length_map] at hl
    refine ⟨(c,eWord u),⟨u,by omega,hc.symm,rfl⟩,?_⟩
    unfold atA
    rw [← he,← hu]
    exact Algebra.sameRun ((wordAt_spec c _).2.1.trans hc)
      (wordAt_spec c _).2.2 s
  · rintro ⟨z,⟨u,hu,hc,he⟩,hz⟩
    refine ⟨u.map move,?_,by simpa using hu,?_⟩
    · intro m hm
      obtain ⟨i,_,rfl⟩ := List.mem_map.mp hm
      exact ⟨i,rfl⟩
    · rw [← hz]
      exact Algebra.sameRun (hc.trans (wordAt_spec _ _).2.1.symm)
        (he.trans (wordAt_spec _ _).2.2.symm) s

def joinABA (s : State) (a b c : Key) := atA (atKey (atA s a) b) c

def routeABA (s t : State) (k : Nat) : Prop :=
  ∃ u v w : List Move, (∀ m ∈ u, onA m) ∧ (∀ m ∈ v, onB m) ∧
    (∀ m ∈ w, onA m) ∧ u.length + v.length + w.length ≤ k ∧
    run (run (run s u) v) w = t

/-- Exact recognition by three independently priced full physical keys.
    In particular, a centre match alone is insufficient at either join. -/
theorem route_iff {s : State} (hs : legal s) (t : State) (k : Nat) :
    routeABA s t k ↔ ∃ a b c : Key, ∃ d e f : Fin (k+1),
      shortKey d.val a ∧ shortKey e.val b ∧ shortKey f.val c ∧
      d.val + e.val + f.val ≤ k ∧ joinABA s a b c = t := by
  constructor
  · rintro ⟨u,v,w,hu,hv,hw,hk,ht⟩
    obtain ⟨a,ha,ea⟩ := (radiusA_keys s _ u.length).1 ⟨u,hu,Nat.le_refl _,rfl⟩
    have h₁ : legal (run s u) := legal_run hs u
    obtain ⟨b,hb,eb⟩ := (radius_keys h₁ v.length).1 ⟨v,hv,Nat.le_refl _,rfl⟩
    have h₂ : legal (run (run s u) v) := legal_run h₁ v
    obtain ⟨c,hc,ec⟩ := (radiusA_keys _ _ w.length).1 ⟨w,hw,Nat.le_refl _,rfl⟩
    have hdu : u.length < k+1 := by omega
    have hdv : v.length < k+1 := by omega
    have hdw : w.length < k+1 := by omega
    exact ⟨a,b,c,⟨_,hdu⟩,⟨_,hdv⟩,⟨_,hdw⟩,ha,hb,hc,hk,by
      unfold joinABA
      rw [ea,eb,ec,ht]⟩
  · rintro ⟨a,b,c,d,e,f,ha,hb,hc,hk,ht⟩
    obtain ⟨u,hu,hdu,eu⟩ := (radiusA_keys s _ d.val).2 ⟨a,ha,rfl⟩
    have h₁ := legal_run hs u
    obtain ⟨v,hv,hdv,ev⟩ := (radius_keys h₁ e.val).2 ⟨b,hb,by rw [eu]⟩
    obtain ⟨w,hw,hdw,ew⟩ := (radiusA_keys (run (run s u) v)
      (atA (run (run s u) v) c) f.val).2 ⟨c,hc,rfl⟩
    refine ⟨u,v,w,hu,hv,hw,by omega,?_⟩
    rw [ew]
    unfold joinABA at ht
    rw [ev]
    exact ht

/-- Reverse the charged route to obtain a physical solution. -/
theorem route_bound {s t : State} {k n : Nat} (h : routeABA s t k)
    (hs : within s n) : within t (n+k) := by
  obtain ⟨u,v,w,_,_,_,hk,ht⟩ := h
  obtain ⟨a,ha,hg⟩ := hs
  let p := u ++ v ++ w
  have he : run s p = t := by simpa only [p,run_append] using ht
  refine ⟨back p ++ a,?_,?_⟩
  · rw [List.length_append,back_length]
    simp only [p,List.length_append]
    omega
  · rw [← he,run_append,ArrivalUnion.undo]
    exact hg

#print axioms radiusA_keys
#print axioms route_iff
#print axioms route_bound
end
end Fto.Construct23.AlternatingRecognition
