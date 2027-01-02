import ProjectedDouble

/-! Fifteen center-preserving entrances, separated by a correlated-sticker
    histogram under the physical B action. -/
namespace Fto.Construct23.ProjectedPalette
open Fto Fto.Algebra Fto.Construct23.ProjectedHead
open Fto.Construct23.ProjectedDouble (pairSite reflect)
open Fto.Construct23.CheckerSideSwap Fto.Construct23.BOrbitKey
open Fto.Construct23.BOrbitForest Fto.Construct23.FullBPhysical
open Fto.Construct23.ArrivalUnion Fto.Construct23.Guard221Symmetry
open Fto.Construct23.GuardSideCodec Fto.Construct23.GuardPatternTransfer
open Fto.Construct23.B03Predecessors Fto.Construct23.SymmetryLegalTransfer

set_option maxRecDepth 100000
set_option maxHeartbeats 8000000

def entrance (i : Fin 15) : List Move :=
  (#[[],[10,12,3,4,2],[2,12,3,4,10],[2,14,3,6,10],
     [2,4,3,12,10],[5,11,4,3,13],[13,14,4,6,5],[5,3,4,11,13],
     [1,12,6,4,9],[1,3,6,11,9],[0,3,7,11,8],[10,12,11,4,2],
     [13,11,12,3,5],[9,11,14,3,1],[8,11,15,3,0]] :
       Array (List Move)).getD i.val []

def source (i : Fin 15) : State := run frame (entrance i)

def sites : List (Site × Site) := (List.finRange 12).map pairSite

def signature (s : State) : List (Nat × Nat) :=
  sites.map (fun p => (s p.1, s p.2))

private theorem sites_closed : ∀ m : Shift,
    (sites.map (fun p => (src (bmove m) p.1, src (bmove m) p.2))).Perm sites := by
  decide +kernel

private theorem signature_step (s : State) (m : Shift) :
    (signature (step s (bmove m))).Perm (signature s) := by
  have h := (sites_closed m).map (fun p => (s p.1, s p.2))
  simpa only [signature, List.map_map, Function.comp_def, step] using h

private theorem signature_run (u : List Shift) (s : State) :
    (signature (run s (u.map bmove))).Perm (signature s) := by
  induction u generalizing s with
  | nil => exact List.Perm.refl _
  | cons m u ih => exact (ih (step s (bmove m))).trans (signature_step s m)

/-! This obstruction is independent of the chosen entrances. A mismatch of
    correlated sticker multisets rules out every B-only transport, regardless
    of its cost. The converse is not needed and is not asserted. -/
theorem signature_apart {s t : State}
    (h : ¬ (signature s).Perm (signature t)) : ¬ Reaches s t := by
  rintro ⟨w,hw,he⟩
  obtain ⟨u,hu⟩ := lift_word w hw
  have hr := signature_run u s
  rw [hu, he] at hr
  exact h hr.symm

private theorem signature_distinct : ∀ i j : Fin 15,
    (signature (source i)).Perm (signature (source j)) → i = j := by
  unfold signature source entrance frame sites
  decide +kernel

theorem source_apart (i j : Fin 15) (hn : i ≠ j) :
    ¬ Reaches (source i) (source j) := by
  apply signature_apart
  exact fun h => hn (signature_distinct i j h)

theorem source_legal (i : Fin 15) : legal (source i) :=
  legal_run (goal_legal (show goal frame from ⟨3,rfl⟩)) _

theorem source_cost (i : Fin 15) : within (source i) 5 := by
  refine ⟨back (entrance i), ?_, ?_⟩
  · rw [back_length]
    exact (by decide +kernel : ∀ i : Fin 15, (entrance i).length ≤ 5) i
  · unfold source
    rw [ArrivalUnion.undo]
    exact ⟨3,rfl⟩

theorem source_agrees : ∀ (i : Fin 15) (j : Site),
    good j → source i j = frame j := by
  unfold good source entrance frame
  decide +kernel

noncomputable def pointFrom (s : State) (z : Shell.Index × Edge) : State :=
  Symmetry.act selector (run (atKey s z) (back headWord))

noncomputable def pointAt (i : Fin 15) (z : Shell.Index × Edge) : State := pointFrom (source i) z

theorem pointFrom_injective {s : State} (hs : legal s) :
    Function.Injective (pointFrom s) := by
  intro z z' he
  have hl (z : Shell.Index × Edge) :=
    legal_run (show legal (atKey s z) from legal_run hs _) (back headWord)
  have hr := reflect (hl z) (hl z') he
  have hh := congrArg (fun s => run s headWord) hr
  rw [undo_right, undo_right] at hh
  exact atKey_injective hs hh

theorem pointFrom_apart {s t : State} (hs : legal s) (ht : legal t)
    (hn : ¬ Reaches s t) (z z' : Shell.Index × Edge) :
    pointFrom s z ≠ pointFrom t z' := by
  intro he
  have hl (s : State) (hs : legal s) (z : Shell.Index × Edge) :=
    legal_run (show legal (atKey s z) from legal_run hs _) (back headWord)
  have hr := reflect (hl s hs z) (hl t ht z') he
  have hh := congrArg (fun s => run s headWord) hr
  rw [undo_right, undo_right] at hh
  have r : Reaches s (atKey t z') := hh ▸ atKey_reaches s z
  exact hn (reaches_trans r (reaches_symm (atKey_reaches t z')))

theorem selected_from {s : State} (ha : ∀ j, good j → s j = frame j)
    (z : Shell.Index × Edge) : sliceMatch (nativeSlices 12) (pointFrom s z) := by
  intro j
  change Symmetry.col selector (run (atKey s z) (back headWord)
    (Symmetry.pos selector (slot false j))) = _
  rw [read_pull]
  have ha := agree (wordAt z.1 z.2) s ha _
    ((head_fits j).1)
  exact (congrArg (Symmetry.col selector) ha).trans (head_fits j).2

theorem cost_from {s : State} (hs : legal s) (hc : within s 5)
    (z : Shell.Index × Edge) : legal (pointFrom s z) ∧ within (pointFrom s z) 21 := by
  have hl : legal (run (atKey s z) (back headWord)) :=
    legal_run (show legal (atKey s z) from legal_run hs _) _
  have hb : within (run (atKey s z) (back headWord)) 21 := by
    have hc := BOrbitForest.bound hs (atKey_reaches s z) hc
    obtain ⟨v,hv,hg⟩ := hc
    refine ⟨headWord ++ v, ?_, ?_⟩
    · rw [List.length_append]
      have hh : headWord.length = 5 := rfl
      omega
    · rw [run_append, undo_right]
      exact hg
  exact ⟨(paired_transfer hl selector 21).1,
    Symmetry.expand (Symmetry.legal_labels hl) hb selector⟩

theorem selected_at (i : Fin 15) (z : Shell.Index × Edge) :
    sliceMatch (nativeSlices 12) (pointAt i z) := selected_from (source_agrees i) z

theorem cost_at (i : Fin 15) (z : Shell.Index × Edge) :
    legal (pointAt i z) ∧ within (pointAt i z) 21 :=
  cost_from (source_legal i) (source_cost i) z

theorem point_same_inj (i : Fin 15) : Function.Injective (pointAt i) := by
  exact pointFrom_injective (source_legal i)

theorem points_apart (i j : Fin 15) (hn : i ≠ j) (z z' : Shell.Index × Edge) :
    pointAt i z ≠ pointAt j z' := by
  exact pointFrom_apart (source_legal i) (source_legal j) (source_apart i j hn) z z'

noncomputable def fibreFrom (s : State) : List State :=
  (List.finRange 933120).map (fun z => pointFrom s (index z))

theorem fibreFrom_length (s : State) : (fibreFrom s).length = 933120 := by
  simp only [fibreFrom, List.length_map, List.length_finRange]

theorem fibreFrom_nodup {s : State} (hs : legal s) : (fibreFrom s).Nodup := by
  apply List.pairwise_map.mpr
  exact (List.nodup_finRange _).imp
    (fun h e => h (index_injective (pointFrom_injective hs e)))

theorem fibreFrom_apart {s t : State} (hs : legal s) (ht : legal t)
    (hn : ¬ Reaches s t) {a b : State} (ha : a ∈ fibreFrom s)
    (hb : b ∈ fibreFrom t) : a ≠ b := by
  obtain ⟨u,_,hu⟩ := List.mem_map.mp ha
  obtain ⟨v,_,hv⟩ := List.mem_map.mp hb
  intro he
  exact pointFrom_apart hs ht hn (index u) (index v) (hu.trans (he.trans hv.symm))

noncomputable def pack {n : Nat} (f : Fin n → State) : List State :=
  (List.finRange n).flatMap (fun i => fibreFrom (f i))

theorem pack_nodup {n : Nat} (f : Fin n → State) (hl : ∀ i, legal (f i))
    (hd : ∀ i j, i ≠ j → ¬ Reaches (f i) (f j)) : (pack f).Nodup := by
  apply ArrivalUnion.FiniteImages.flat_nodup (List.finRange n) (fun i => fibreFrom (f i))
  · intro i _; exact fibreFrom_nodup (hl i)
  · intro i _ j _ hn a ha b hb
    exact fibreFrom_apart (hl i) (hl j) (hd i j hn) ha hb
  · exact List.nodup_finRange _

theorem pack_length {n : Nat} (f : Fin n → State) : (pack f).length = n * 933120 := by
  have aux (xs : List (Fin n)) :
      (xs.flatMap (fun i => fibreFrom (f i))).length = xs.length * 933120 := by
    induction xs with
    | nil => simp only [List.flatMap_nil, List.length_nil, Nat.zero_mul]
    | cons x xs ih =>
      simp only [List.flatMap_cons, List.length_append, fibreFrom_length,
        ih, List.length_cons, Nat.succ_mul]
      omega
  simpa only [pack, List.length_finRange] using aux (List.finRange n)

theorem pack_spec {n : Nat} (f : Fin n → State) (hl : ∀ i, legal (f i))
    (hc : ∀ i, within (f i) 5) (ha : ∀ i j, good j → f i j = frame j)
    {s : State} (hs : s ∈ pack f) :
    legal s ∧ sliceMatch (nativeSlices 12) s ∧ within s 21 := by
  obtain ⟨i,_,hi⟩ := List.mem_flatMap.mp hs
  obtain ⟨z,_,hz⟩ := List.mem_map.mp hi
  subst s
  exact ⟨(cost_from (hl i) (hc i) _).1, selected_from (ha i) _,
    (cost_from (hl i) (hc i) _).2⟩

noncomputable def fibre (i : Fin 15) : List State := fibreFrom (source i)

theorem fibre_nodup (i : Fin 15) : (fibre i).Nodup := by
  apply List.pairwise_map.mpr
  exact (List.nodup_finRange _).imp
    (fun h e => h (index_injective (point_same_inj i e)))

theorem fibre_length (i : Fin 15) : (fibre i).length = 933120 := by
  exact fibreFrom_length (source i)

noncomputable def all : List State := (List.finRange 15).flatMap fibre

theorem all_nodup : all.Nodup := by
  apply ArrivalUnion.FiniteImages.flat_nodup (List.finRange 15) fibre
  · intro i _; exact fibre_nodup i
  · intro i _ j _ hn a ha b hb he
    obtain ⟨u,_,hu⟩ := List.mem_map.mp ha
    obtain ⟨v,_,hv⟩ := List.mem_map.mp hb
    exact points_apart i j hn (index u) (index v) (hu.trans (he.trans hv.symm))
  · exact List.nodup_finRange _

private theorem flat_length (xs : List (Fin 15)) :
    (xs.flatMap fibre).length = xs.length * 933120 := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.flatMap_cons, List.length_append, fibre_length, ih,
      List.length_cons, Nat.succ_mul]
    omega

theorem all_length : all.length = 13996800 := by
  change ((List.finRange 15).flatMap fibre).length = _
  rw [flat_length, List.length_finRange]

theorem all_spec (s : State) (hs : s ∈ all) :
    legal s ∧ sliceMatch (nativeSlices 12) s ∧ within s 21 := by
  obtain ⟨i,_,hi⟩ := List.mem_flatMap.mp hs
  obtain ⟨z,_,hz⟩ := List.mem_map.mp hi
  subst s
  exact ⟨(cost_at _ _).1, selected_at _ _, (cost_at _ _).2⟩

/-- The first entrance is exactly the original fixed-head B orbit. -/
theorem baseline_eq : fibreFrom (source 0) = ProjectedHead.inventory headWord := rfl

noncomputable def extra : List State := pack (fun i : Fin 14 => source i.succ)

theorem extra_nodup : extra.Nodup := by
  apply pack_nodup
  · intro i; exact source_legal _
  · intro i j hn
    apply source_apart
    intro he
    apply hn
    apply Fin.ext
    have hv := congrArg Fin.val he
    change i.val + 1 = j.val + 1 at hv
    omega

theorem extra_length : extra.length = 13063680 := by
  exact pack_length (fun i : Fin 14 => source i.succ)

theorem extra_spec {s : State} (hs : s ∈ extra) :
    legal s ∧ sliceMatch (nativeSlices 12) s ∧ within s 21 :=
  pack_spec _ (fun _ => source_legal _) (fun _ => source_cost _)
    (fun _ => source_agrees _) hs

theorem extra_disjoint_baseline {s : State} (hs : s ∈ extra) :
    s ∉ ProjectedHead.inventory headWord := by
  rw [← baseline_eq]
  obtain ⟨i,_,hi⟩ := List.mem_flatMap.mp hs
  intro hz
  obtain ⟨u,_,hu⟩ := List.mem_map.mp hi
  obtain ⟨v,_,hv⟩ := List.mem_map.mp hz
  exact pointFrom_apart (source_legal _) (source_legal 0)
    (source_apart _ _ (Fin.succ_ne_zero i)) (index u) (index v)
    (hu.trans hv.symm)

#print axioms extra_disjoint_baseline

#print axioms source_apart
#print axioms all_nodup
#print axioms all_spec
end Fto.Construct23.ProjectedPalette
