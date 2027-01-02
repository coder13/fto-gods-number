import SliceSymmetry
import SliceSignatureData
import SymmetryInverse
import ExtendedCorner
namespace Fto.Construct23.SliceSignature
open Fto Fto.Construct23.WeakSliceFiber Fto.Construct23.WeakSliceCore
open Fto.Construct23.SliceSymmetry Fto.Construct23.SliceSignatureData

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def edgeSite (j : Fin 12) : Site := Fin.ofNat 60 (24+j.val)
def code (s : State) : Nat :=
  (List.finRange 12).foldr (fun j acc => s (edgeSite j) + 64*acc) 0
def sig (a : Symmetry.Index) : Nat := code (Symmetry.act a (state controlMid))

private theorem edgeSite_bounds : ∀ j : Fin 12,
    24 ≤ (edgeSite j).val ∧ (edgeSite j).val < 36 := by decide +kernel
private theorem pos0 : ∀ (c : Symmetry.Relabeling) (j : Fin 12),
    24 ≤ (Symmetry.pos (0,c) (edgeSite j)).val ∧
      (Symmetry.pos (0,c) (edgeSite j)).val < 36 := by decide +kernel
private theorem pos1 : ∀ (c : Symmetry.Relabeling) (j : Fin 12),
    24 ≤ (Symmetry.pos (1,c) (edgeSite j)).val ∧
      (Symmetry.pos (1,c) (edgeSite j)).val < 36 := by decide +kernel
private theorem pos2 : ∀ (c : Symmetry.Relabeling) (j : Fin 12),
    24 ≤ (Symmetry.pos (2,c) (edgeSite j)).val ∧
      (Symmetry.pos (2,c) (edgeSite j)).val < 36 := by decide +kernel
private theorem pos3 : ∀ (c : Symmetry.Relabeling) (j : Fin 12),
    24 ≤ (Symmetry.pos (3,c) (edgeSite j)).val ∧
      (Symmetry.pos (3,c) (edgeSite j)).val < 36 := by decide +kernel
private theorem pos4 : ∀ (c : Symmetry.Relabeling) (j : Fin 12),
    24 ≤ (Symmetry.pos (4,c) (edgeSite j)).val ∧
      (Symmetry.pos (4,c) (edgeSite j)).val < 36 := by decide +kernel
private theorem pos5 : ∀ (c : Symmetry.Relabeling) (j : Fin 12),
    24 ≤ (Symmetry.pos (5,c) (edgeSite j)).val ∧
      (Symmetry.pos (5,c) (edgeSite j)).val < 36 := by decide +kernel
private theorem pos6 : ∀ (c : Symmetry.Relabeling) (j : Fin 12),
    24 ≤ (Symmetry.pos (6,c) (edgeSite j)).val ∧
      (Symmetry.pos (6,c) (edgeSite j)).val < 36 := by decide +kernel
private theorem pos7 : ∀ (c : Symmetry.Relabeling) (j : Fin 12),
    24 ≤ (Symmetry.pos (7,c) (edgeSite j)).val ∧
      (Symmetry.pos (7,c) (edgeSite j)).val < 36 := by decide +kernel
private theorem pos8 : ∀ (c : Symmetry.Relabeling) (j : Fin 12),
    24 ≤ (Symmetry.pos (8,c) (edgeSite j)).val ∧
      (Symmetry.pos (8,c) (edgeSite j)).val < 36 := by decide +kernel
private theorem pos9 : ∀ (c : Symmetry.Relabeling) (j : Fin 12),
    24 ≤ (Symmetry.pos (9,c) (edgeSite j)).val ∧
      (Symmetry.pos (9,c) (edgeSite j)).val < 36 := by decide +kernel
private theorem pos10 : ∀ (c : Symmetry.Relabeling) (j : Fin 12),
    24 ≤ (Symmetry.pos (10,c) (edgeSite j)).val ∧
      (Symmetry.pos (10,c) (edgeSite j)).val < 36 := by decide +kernel
private theorem pos11 : ∀ (c : Symmetry.Relabeling) (j : Fin 12),
    24 ≤ (Symmetry.pos (11,c) (edgeSite j)).val ∧
      (Symmetry.pos (11,c) (edgeSite j)).val < 36 := by decide +kernel

theorem pos_edge (a : Symmetry.Index) (j : Fin 12) :
    24 ≤ (Symmetry.pos a (edgeSite j)).val ∧ (Symmetry.pos a (edgeSite j)).val < 36 := by
  rcases a with ⟨r,c⟩
  have h : r.val = 0 ∨ r.val = 1 ∨ r.val = 2 ∨ r.val = 3 ∨ r.val = 4 ∨ r.val = 5 ∨ r.val = 6 ∨ r.val = 7 ∨ r.val = 8 ∨ r.val = 9 ∨ r.val = 10 ∨ r.val = 11 := by have := r.isLt; omega
  rcases h with h0 | h1 | h2 | h3 | h4 | h5 | h6 | h7 | h8 | h9 | h10 | h11
  · have e : r = 0 := Fin.ext h0
    subst r
    exact pos0 c j
  · have e : r = 1 := Fin.ext h1
    subst r
    exact pos1 c j
  · have e : r = 2 := Fin.ext h2
    subst r
    exact pos2 c j
  · have e : r = 3 := Fin.ext h3
    subst r
    exact pos3 c j
  · have e : r = 4 := Fin.ext h4
    subst r
    exact pos4 c j
  · have e : r = 5 := Fin.ext h5
    subst r
    exact pos5 c j
  · have e : r = 6 := Fin.ext h6
    subst r
    exact pos6 c j
  · have e : r = 7 := Fin.ext h7
    subst r
    exact pos7 c j
  · have e : r = 8 := Fin.ext h8
    subst r
    exact pos8 c j
  · have e : r = 9 := Fin.ext h9
    subst r
    exact pos9 c j
  · have e : r = 10 := Fin.ext h10
    subst r
    exact pos10 c j
  · have e : r = 11 := Fin.ext h11
    subst r
    exact pos11 c j

theorem codes_length : codes.length = 576 := by decide +kernel
theorem codes_nodup : codes.Nodup := by decide +kernel
private theorem link0 : ∀ c : Symmetry.Relabeling,
    sig (0,c) = codes.getD (48*0+c.val) 0 := by decide +kernel
private theorem link1 : ∀ c : Symmetry.Relabeling,
    sig (1,c) = codes.getD (48*1+c.val) 0 := by decide +kernel
private theorem link2 : ∀ c : Symmetry.Relabeling,
    sig (2,c) = codes.getD (48*2+c.val) 0 := by decide +kernel
private theorem link3 : ∀ c : Symmetry.Relabeling,
    sig (3,c) = codes.getD (48*3+c.val) 0 := by decide +kernel
private theorem link4 : ∀ c : Symmetry.Relabeling,
    sig (4,c) = codes.getD (48*4+c.val) 0 := by decide +kernel
private theorem link5 : ∀ c : Symmetry.Relabeling,
    sig (5,c) = codes.getD (48*5+c.val) 0 := by decide +kernel
private theorem link6 : ∀ c : Symmetry.Relabeling,
    sig (6,c) = codes.getD (48*6+c.val) 0 := by decide +kernel
private theorem link7 : ∀ c : Symmetry.Relabeling,
    sig (7,c) = codes.getD (48*7+c.val) 0 := by decide +kernel
private theorem link8 : ∀ c : Symmetry.Relabeling,
    sig (8,c) = codes.getD (48*8+c.val) 0 := by decide +kernel
private theorem link9 : ∀ c : Symmetry.Relabeling,
    sig (9,c) = codes.getD (48*9+c.val) 0 := by decide +kernel
private theorem link10 : ∀ c : Symmetry.Relabeling,
    sig (10,c) = codes.getD (48*10+c.val) 0 := by decide +kernel
private theorem link11 : ∀ c : Symmetry.Relabeling,
    sig (11,c) = codes.getD (48*11+c.val) 0 := by decide +kernel

theorem sig_link (r : Symmetry.Rotation) (c : Symmetry.Relabeling) :
    sig (r,c) = codes.getD (48*r.val+c.val) 0 := by
  have h : r.val = 0 ∨ r.val = 1 ∨ r.val = 2 ∨ r.val = 3 ∨ r.val = 4 ∨ r.val = 5 ∨ r.val = 6 ∨ r.val = 7 ∨ r.val = 8 ∨ r.val = 9 ∨ r.val = 10 ∨ r.val = 11 := by have := r.isLt; omega
  rcases h with h0 | h1 | h2 | h3 | h4 | h5 | h6 | h7 | h8 | h9 | h10 | h11
  · have e : r = 0 := Fin.ext h0
    subst r
    exact link0 c
  · have e : r = 1 := Fin.ext h1
    subst r
    exact link1 c
  · have e : r = 2 := Fin.ext h2
    subst r
    exact link2 c
  · have e : r = 3 := Fin.ext h3
    subst r
    exact link3 c
  · have e : r = 4 := Fin.ext h4
    subst r
    exact link4 c
  · have e : r = 5 := Fin.ext h5
    subst r
    exact link5 c
  · have e : r = 6 := Fin.ext h6
    subst r
    exact link6 c
  · have e : r = 7 := Fin.ext h7
    subst r
    exact link7 c
  · have e : r = 8 := Fin.ext h8
    subst r
    exact link8 c
  · have e : r = 9 := Fin.ext h9
    subst r
    exact link9 c
  · have e : r = 10 := Fin.ext h10
    subst r
    exact link10 c
  · have e : r = 11 := Fin.ext h11
    subst r
    exact link11 c

theorem sig_injective : Function.Injective sig := by
  rintro ⟨r,c⟩ ⟨s,d⟩ h
  change sig (r,c) = sig (s,d) at h
  rw [sig_link r c, sig_link s d] at h
  have hi : 48*r.val+c.val < codes.length := by
    rw [codes_length]
    have := r.isLt
    have := c.isLt
    omega
  have hj : 48*s.val+d.val < codes.length := by
    rw [codes_length]
    have := s.isLt
    have := d.isLt
    omega
  have e : codes[48*r.val+c.val] = codes[48*s.val+d.val] := by
    rw [List.getElem_eq_getD 0, List.getElem_eq_getD 0]
    exact h
  have n := codes_nodup.getElem_inj.mp e
  have hr : r = s := Fin.ext (by have := c.isLt; have := d.isLt; omega)
  have hc : c = d := Fin.ext (by have := c.isLt; have := d.isLt; omega)
  subst s
  subst d
  rfl

private theorem code_congr {s t : State}
    (h : ∀ j : Fin 12, s (edgeSite j) = t (edgeSite j)) : code s = code t := by
  have e : (fun (j : Fin 12) (acc : Nat) => s (edgeSite j) + 64*acc) =
      (fun j acc => t (edgeSite j) + 64*acc) := by
    funext j acc
    rw [h]
  unfold code
  rw [e]

theorem sig_core (a : Symmetry.Index) (c : Shell.Index) :
    code (Symmetry.act a (state (middle c))) = sig a := by
  apply code_congr
  intro j
  change Symmetry.col a (state (middle c) (Symmetry.pos a (edgeSite j))) =
    Symmetry.col a (state controlMid (Symmetry.pos a (edgeSite j)))
  obtain ⟨lo,hi⟩ := pos_edge a j
  rw [core_edge c _ lo hi]

/-- The edge signature is a sound rejection key for the earlier
    transported corner-bank family. Separation of the finite keys is a
    separate obligation. -/
theorem disjoint_prior {i : Fin 29} {a b : Symmetry.Index} {c : Shell.Index}
    {d : Fto.Construct23.WeakestMixedCorner.Index}
    (apart : sig a ≠ code (Symmetry.act b (Fto.Construct23.ExtendedCorner.base i))) :
    Symmetry.act a (state (middle c)) ≠ Symmetry.act b
      (run (Fto.Construct23.ExtendedCorner.base i)
        (Fto.Construct23.WeakestMixedCorner.word d)) := by
  intro h
  have e := congrArg code h
  rw [sig_core] at e
  apply apart
  apply e.trans
  apply code_congr
  intro j
  change Symmetry.col b (run _ _ (Symmetry.pos b (edgeSite j))) =
    Symmetry.col b (Fto.Construct23.ExtendedCorner.base i (Symmetry.pos b (edgeSite j)))
  have hb := (pos_edge b j).1
  exact congrArg (Symmetry.col b) (Fto.Construct23.MixedCornerBank.base_fixed
    _ _ (Fto.Construct23.WeakestMixedCorner.word_fixed d) _ hb)

/-- All paired images of the fixed physical fiber are disjoint. -/
theorem images_injective : Function.Injective
    (fun z : Symmetry.Index × Shell.Index =>
      Symmetry.act z.1 (state (middle z.2))) := by
  rintro ⟨a,c⟩ ⟨b,d⟩ h
  change Symmetry.act a (state (middle c)) = Symmetry.act b (state (middle d)) at h
  have he := congrArg code h
  rw [sig_core, sig_core] at he
  have hab := sig_injective he
  subst b
  have ec := Fto.Construct23.SymmetryInverse.act_injective a _ _
    (Symmetry.legal_labels (covered _ (middle_onB c)).1)
    (Symmetry.legal_labels (covered _ (middle_onB d)).1) h
  have hcd := Fto.Construct23.SelectedTritLink.unique_core ec
  subst d
  rfl

def index (n : Fin 6635520) : Symmetry.Index × Shell.Index :=
  ((Fin.ofNat 12 (n.val / 552960), Fin.ofNat 48 ((n.val / 11520) % 48)),
    Fin.ofNat 11520 (n.val % 11520))

theorem index_injective : Function.Injective index := by
  intro x y h
  have a := congrArg (fun z : Symmetry.Index × Shell.Index => z.1.1.val) h
  have b := congrArg (fun z : Symmetry.Index × Shell.Index => z.1.2.val) h
  have c := congrArg (fun z : Symmetry.Index × Shell.Index => z.2.val) h
  change (x.val / 552960) % 12 = (y.val / 552960) % 12 at a
  change ((x.val / 11520) % 48) % 48 = ((y.val / 11520) % 48) % 48 at b
  change (x.val % 11520) % 11520 = (y.val % 11520) % 11520 at c
  apply Fin.ext
  have := x.isLt
  have := y.isLt
  omega

noncomputable def point (n : Fin 6635520) : State :=
  Symmetry.act (index n).1 (state (middle (index n).2))

theorem point_injective : Function.Injective point := images_injective.comp index_injective

/-- Exactly 6,635,520 distinct states in the paired images of the
    fixed fiber, each with a sixteen-turn bound. -/
theorem concrete :
    (((List.finRange 6635520).map point).Nodup ∧
      ((List.finRange 6635520).map point).length = 6635520) ∧
      ∀ s ∈ (List.finRange 6635520).map point, legal s ∧ within s 16 := by
  refine ⟨⟨Fto.Construct23.GuardCoreOrbit.distinct_images _ _
    (List.nodup_finRange _) point_injective, by simp⟩, ?_⟩
  intro s hs
  obtain ⟨n,_,rfl⟩ := List.mem_map.mp hs
  have h := covered _ (middle_onB (index n).2)
  exact ⟨(Fto.Construct23.SymmetryLegalTransfer.paired_transfer h.1 (index n).1 16).1,
    Symmetry.expand (Symmetry.legal_labels h.1) h.2 (index n).1⟩

#print axioms sig_injective
#print axioms sig_core
#print axioms disjoint_prior
#print axioms images_injective
#print axioms concrete
end Fto.Construct23.SliceSignature
