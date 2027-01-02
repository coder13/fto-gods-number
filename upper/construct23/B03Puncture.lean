import Guard221Symmetry
import ArrivalUnion

/-! A punctured selected-slice certificate. The exceptions are removed
    jointly before classifying starts that lose every affordable entrance. -/
namespace Fto.Construct23.B03Puncture
open Fto Fto.Construct23.Guard221Symmetry
open Fto.Construct23.SymmetryLegalTransfer

set_option maxHeartbeats 2000000

def scramble03 : List Move := [2,8,4,3,14,11,8,2,6,4,3,9,12,3,0,14,12,0,10,9,8,9,8,0,3]
def b03 : State := run solved scramble03
def solution03 : List Move := [11,4,7,3,4,15,2,15,1,12,2,13,0,9,12,10,4,6,10,5,10,3,0]

/-- Link the native receipt to its literal 60-site state. -/
theorem literal03 : ∀ i : Site, b03 i = ((0x272b2a28272a25242927282b2b282a2426292525242926261c202322181e1f1d211a1b19070503010702060502040006000305060701040204010300 : Nat) >>> (8*i.val)) % 256 := by
  decide +kernel

theorem legal03 : legal b03 := ⟨scramble03,rfl⟩

theorem bound03 : within b03 23 := by
  refine ⟨solution03,by decide,3,?_⟩
  funext i
  exact (by decide +kernel : ∀ j : Site,
    run b03 solution03 j = solved (Fin.ofNat 60 (readSite (frameRow 3) j))) i

def orbit03 (s : State) : Prop := ∃ a : Symmetry.Index, Symmetry.act a b03 = s

theorem orbit03_bound {s : State} (h : orbit03 s) : within s 23 := by
  obtain ⟨a,rfl⟩ := h
  exact Symmetry.expand (Symmetry.legal_labels legal03) bound03 a

/-- An entrance includes its physical endpoint and all transport data. -/
def entrance (s t : State) : Prop :=
  ∃ w : List Move, w.length ≤ 2 ∧ ∃ a b : Symmetry.Index,
    Symmetry.act b (Symmetry.act a (run s w)) = t

def selected {N : Nat} (slices : Fin N → Slice) (s : State) : Prop :=
  ∃ j, sliceMatch (slices j) s

def lost {N : Nat} (slices : Fin N → Slice) (O : State → Prop) (s : State) : Prop :=
  ∀ t, entrance s t → selected slices t → O t

/-- A surviving entrance costs at most two plus the destination's 21. -/
theorem safe_bound {N : Nat} (slices : Fin N → Slice) (O : State → Prop)
    (solve : ∀ s, legal s → selected slices s → ¬ O s → within s 21)
    {s t : State} (hs : legal s) (he : entrance s t)
    (ht : selected slices t) (ho : ¬ O t) : within s 23 := by
  obtain ⟨w,hw,a,b,rfl⟩ := he
  have ha := paired_transfer (legal_run hs w) a 21
  have hb := paired_transfer ha.1 b 21
  exact prepend (ha.2 (hb.2 (solve _ hb.1 ht ho))) (by omega)

/-- Conditional global bound with the exact lost-entrance obligation.
    Deleting several orbits is allowed by taking O to be their union. -/
theorem upper_punctured {N : Nat} (slices : Fin N → Slice) (O : State → Prop)
    (solve : ∀ s, legal s → selected slices s → ¬ O s → within s 21)
    (patch : ∀ s, legal s → lost slices O s → within s 23) : upper 23 := by
  classical
  intro s hs
  by_cases h : lost slices O s
  · exact patch s hs h
  · have hex : ∃ t, entrance s t ∧ selected slices t ∧ ¬ O t := by
      by_cases hn : ∃ t, entrance s t ∧ selected slices t ∧ ¬ O t
      · exact hn
      · exfalso
        apply h
        intro t he ht
        by_cases ho : O t
        · exact ho
        · exact False.elim (hn ⟨t,he,ht,ho⟩)
    obtain ⟨t,he,ht,ho⟩ := hex
    exact safe_bound slices O solve hs he ht ho

/-- A finite orbit-representative certificate suffices for the patch.
    Classification of every lost start is a separate obligation. -/
theorem upper_finite_patch {N K : Nat} (slices : Fin N → Slice)
    (O : State → Prop) (rep : Fin K → State)
    (legal_rep : ∀ k, legal (rep k))
    (solve_rep : ∀ k, within (rep k) 23)
    (solve : ∀ s, legal s → selected slices s → ¬ O s → within s 21)
    (classify : ∀ s, legal s → lost slices O s →
      ∃ k a, Symmetry.act a (rep k) = s) : upper 23 := by
  apply upper_punctured slices O solve
  intro s hs hl
  obtain ⟨k,a,ha⟩ := classify s hs hl
  rw [← ha]
  exact Symmetry.expand (Symmetry.legal_labels (legal_rep k)) (solve_rep k) a

/-- Joint loss means each entrance hits some deleted set. The deleted
    set may depend on the entrance. -/
theorem joint_loss {N K : Nat} (slices : Fin N → Slice)
    (O : Fin K → State → Prop) (s : State) :
    lost slices (fun t => ∃ k, O k t) s ↔
      ∀ t, entrance s t → selected slices t → ∃ k, O k t := Iff.rfl

theorem single_loss_implies_joint {N K : Nat} (slices : Fin N → Slice)
    (O : Fin K → State → Prop) (s : State) (k : Fin K)
    (h : lost slices (O k) s) : lost slices (fun t => ∃ j, O j t) s :=
  fun t he ht => ⟨k,h t he ht⟩

/-- Each individual deletion can be safe while their union loses
    every entrance. This finite counterexample prevents summing patches. -/
theorem joint_loss_counterexample :
    (∀ k : Fin 2, ∃ t : Fin 2, t ≠ k) ∧
      (∀ t : Fin 2, ∃ k : Fin 2, t = k) ∧
      ¬ (∃ k : Fin 2, ∀ t : Fin 2, t = k) := by decide +kernel

/-- The six direct bypass receipts supplied by the independent audit. -/
def bypassState (k : Fin 6) : State :=
  readSite (([477586987228056923132727846585182676820456392135233000204397355045548432336790750274764689929219599907403678759915589602552116470259177574433536,526364865803483789141458255185025445705018380020852416325838458185916317156776121783804498211521156683983425710074240903824551872598400607323136,514217609235996184892258258222781259337163901956642742353010967775873715344055555840772932350287193008481243766582665752937482727992279085090306,526412313832600081919239521329522490265799259121100662606969463867431891604407058857553897968725708184884427327628254900185320478248524083955461,489781687463628516863541183211879361992222813889476225096818834276771568613793730085852508116704232680477335540208690274445417967172263910377221,526412312387451191507602246867482190215841233776213757679738789394986598116524380414098448059408629315009237722816466281568945767464515496052226] : List Nat).getD k.val 0)

def bypassWord (k : Fin 6) : List Move :=
  ([[14,3,7,9,12,7,12,7,6,4,1,0,1,0,1,15,14,8,10,8,2,8],[15,5,12,8,2,1,10,6,3,7,6,11,15,2,13,9,14,7,11,12,11,15,12],[1,4,2,0,9,2,15,8,1,8,11,12,10,6,2,3,12,11,15,4,14,7,12],[4,14,12,11,2,8,13,2,8,1,7,14,15,11,12,6,10,1,8,3,12,3,4],[11,7,4,7,12,1,13,0,1,0,11,6,7,12,11,10,5,2,5,7,3,14,9],[13,4,15,10,11,15,13,1,11,9,13,8,12,10,14,8,1,0,13,10,0,5,0]] : List (List Move)).getD k.val []

def bypassFrame (k : Fin 6) : Fin 12 :=
  ([2,2,0,5,9,5] : List (Fin 12)).getD k.val 0

theorem bypass_replay (k : Fin 6) :
    run (bypassState k) (bypassWord k) =
      (fun i => solved (Fin.ofNat 60 (readSite (frameRow (bypassFrame k).val) i))) := by
  funext i
  exact (by decide +kernel : ∀ k : Fin 6, ∀ i : Site,
    run (bypassState k) (bypassWord k) i =
      solved (Fin.ofNat 60 (readSite (frameRow (bypassFrame k).val) i))) k i

theorem bypass_bound (k : Fin 6) : legal (bypassState k) ∧ within (bypassState k) 23 := by
  have hg : goal (run (bypassState k) (bypassWord k)) :=
    ⟨bypassFrame k,bypass_replay k⟩
  have hl := legal_run (goal_legal hg) (ArrivalUnion.back (bypassWord k))
  rw [ArrivalUnion.undo] at hl
  exact ⟨hl, bypassWord k, (by decide +kernel : ∀ k : Fin 6, (bypassWord k).length ≤ 23) k, hg⟩

/-- The B03 deletion is safe provided the 21-turn premise outside its
    orbit and the classification of *all* lost starts are established. -/
theorem upper_B03 {N : Nat} (slices : Fin N → Slice)
    (solve : ∀ s, legal s → selected slices s → ¬ orbit03 s → within s 21)
    (classify : ∀ s, legal s → lost slices orbit03 s →
      ∃ k : Fin 6, ∃ a : Symmetry.Index, Symmetry.act a (bypassState k) = s) :
    upper 23 :=
  upper_finite_patch slices orbit03 bypassState
    (fun k => (bypass_bound k).1) (fun k => (bypass_bound k).2) solve classify

#print axioms bypass_bound
#print axioms upper_B03
#print axioms bound03
#print axioms orbit03_bound
#print axioms upper_finite_patch
#print axioms joint_loss_counterexample
end Fto.Construct23.B03Puncture
