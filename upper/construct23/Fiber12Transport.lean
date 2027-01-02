import Fiber12Scope
import ProjectedTarget
namespace Fto.Construct23.Fiber12Transport
open Fto Fto.Algebra Fto.Construct23.BOrbitForest Fto.Construct23.CenterFiberGeneral Fto.Construct23.Fiber12Scope
set_option maxRecDepth 100000
set_option maxHeartbeats 0
def literal : State := fun i =>
  ((0x2b2b2a2a2b282924242a2827282727292525262529262624191a23181c1f1b1d2220211e040006020305060001030004050301070402070106050702 : Nat) >>> (8*i.val)) % 256
def idx (n : Fin 576) : Symmetry.Index :=
  (⟨n.val / 48, by have := n.isLt; omega⟩, ⟨n.val % 48, by omega⟩)
def key (s : State) : Nat :=
  s 36 + 64*s 37 + 4096*s 39 + 262144*s 43 + 16777216*s 41 + 1073741824*s 44
def code (n : Fin 576) := key (Symmetry.act (idx n) literal)
theorem nod : ((List.finRange 576).map code).Nodup := by
  decide +kernel

private theorem target_eq : target = literal := by
  funext i
  unfold target literal
  revert i
  decide +kernel

private theorem code_inj : Function.Injective code := by
  intro a b hab
  let l := (List.finRange 576).map code
  have hl : l.length = 576 := by simp [l]
  have ha : a.val < l.length := by rw [hl]; exact a.isLt
  have hb : b.val < l.length := by rw [hl]; exact b.isLt
  have ea : l[a.val] = code a := by
    simp only [l, List.getElem_map, List.getElem_finRange]
    rfl
  have eb : l[b.val] = code b := by
    simp only [l, List.getElem_map, List.getElem_finRange]
    rfl
  have hn : l.Nodup := nod
  apply Fin.ext
  exact (hn.getElem_inj).1 (ea.trans (hab.trans eb.symm))

private theorem center_pos (a : Symmetry.Index) :
    36 ≤ (Symmetry.pos a 36).val ∧ 36 ≤ (Symmetry.pos a 37).val ∧
    36 ≤ (Symmetry.pos a 39).val ∧ 36 ≤ (Symmetry.pos a 43).val ∧
    36 ≤ (Symmetry.pos a 41).val ∧ 36 ≤ (Symmetry.pos a 44).val := by
  have h : ∀ (r : Fin 12) (c : Fin 48),
      36 ≤ (Symmetry.pos (r,c) 36).val ∧ 36 ≤ (Symmetry.pos (r,c) 37).val ∧
      36 ≤ (Symmetry.pos (r,c) 39).val ∧ 36 ≤ (Symmetry.pos (r,c) 43).val ∧
      36 ≤ (Symmetry.pos (r,c) 41).val ∧ 36 ≤ (Symmetry.pos (r,c) 44).val := by
    decide +kernel
  exact h a.1 a.2

private theorem key_transport (a : Symmetry.Index) {s : State}
    (h : centers s target) :
    key (Symmetry.act a s) = key (Symmetry.act a literal) := by
  rw [target_eq] at h
  obtain ⟨h₁,h₂,h₃,h₄,h₅,h₆⟩ := center_pos a
  unfold key Symmetry.act
  rw [h _ h₁, h _ h₂, h _ h₃, h _ h₄, h _ h₅, h _ h₆]

/-- The 576 transported copies of this physical fiber are disjoint.
    No assumption of a free action on arbitrary FTO states is used. -/
theorem transport_separated (a b : Fin 576) {s t : State}
    (hs : centers s target) (ht : centers t target)
    (he : Symmetry.act (idx a) s = Symmetry.act (idx b) t) : a = b := by
  apply code_inj
  change key (Symmetry.act (idx a) literal) = key (Symmetry.act (idx b) literal)
  exact (key_transport _ hs).symm.trans ((congrArg key he).trans (key_transport _ ht))

/-- A charged certificate on any part of the fiber transports without
    extra turns to each of the disjoint copies. -/
theorem transport_cost {s : State} {k : Nat} (hs : legal s)
    (h : within s k) (a : Fin 576) :
    legal (Symmetry.act (idx a) s) ∧ within (Symmetry.act (idx a) s) k := by
  exact ⟨(Fto.Construct23.SymmetryLegalTransfer.paired_transfer hs (idx a) k).1,
    Symmetry.expand (Symmetry.legal_labels hs) h (idx a)⟩

/-- A concrete member of the fiber using a six-turn B entrance. -/
def witness : State :=
  Fto.Construct23.ProjectedTarget.encode
    (run (Fto.Construct23.ProjectedPalette.source 4)
      (([2,5,3,2,0,2] : List Shift).map Fto.Construct23.CheckerSideSwap.bmove))

private def packedSource : State := fun i =>
  ((0x2a2a2a2b2b2b26242927272728282829292524262425262518202322211a1b191f1e1c1d030004010605070200060204050600030705030107010402 : Nat) >>> (8*i.val)) % 256

private def packedFrame : State := fun i =>
  ((0x2a2a2a2b2b2b262626272727282828292929242424252525212023221b1a18191f1e1c1d030004010605070202070104050600030602040007050301 : Nat) >>> (8*i.val)) % 256

private theorem frame_eq : Fto.Construct23.ProjectedHead.frame = packedFrame := by
  funext i
  unfold Fto.Construct23.ProjectedHead.frame packedFrame
  revert i
  decide +kernel

private theorem source_eq : Fto.Construct23.ProjectedPalette.source 4 = packedSource := by
  funext i
  unfold Fto.Construct23.ProjectedPalette.source packedSource
  rw [frame_eq]
  unfold packedFrame
  revert i
  decide +kernel

set_option maxHeartbeats 8000000 in
theorem witness_spec : legal witness ∧ centers witness target ∧ within witness 16 := by
  open Fto.Construct23.ProjectedTarget Fto.Construct23.ProjectedPalette
    Fto.Construct23.CheckerSideSwap in
  let u : List Shift := [2,5,3,2,0,2]
  have hs := source_legal 4
  have hr : legal (run (source 4) (u.map bmove)) := legal_run hs _
  have ht : legal witness := encode_legal hr
  have hw : within witness 16 := by
    have hrad : radius (source 4) (decode witness) 6 := by
      change radius (source 4) (decode (encode (run (source 4) (u.map bmove)))) 6
      rw [decode_encode hr]
      exact ⟨u.map bmove, by
        intro m hm
        obtain ⟨j,_,rfl⟩ := List.mem_map.mp hm
        exact bmove_onB j, by decide, rfl⟩
    exact (priced_target hs ht (source_agrees 4) (source_cost 4) hrad (by decide)).2
  refine ⟨ht,?_,hw⟩
  rw [target_eq]
  unfold centers witness encode
  rw [source_eq]
  unfold packedSource
  intro i hi
  revert i
  decide +kernel

/-- The concrete witness yields 576 pairwise distinct legal states with
    certified cost at most sixteen. Their novelty against other banks is open. -/
theorem witness_orbit :
    Function.Injective (fun a : Fin 576 => Symmetry.act (idx a) witness) ∧
    ∀ a : Fin 576, legal (Symmetry.act (idx a) witness) ∧
      within (Symmetry.act (idx a) witness) 16 := by
  refine ⟨?_, fun a => transport_cost witness_spec.1 witness_spec.2.2 a⟩
  intro a b h
  exact transport_separated a b witness_spec.2.1 witness_spec.2.1 h

#print axioms transport_separated
#print axioms transport_cost
#print axioms witness_spec
#print axioms witness_orbit
end Fto.Construct23.Fiber12Transport
