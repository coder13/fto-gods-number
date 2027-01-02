import MixedSliceTranslations

/-! Uniform physical certificates for variable B trits and short exits.
The corner core may vary freely. The exit is required to avoid the
core-sensitive tips on the sites being compared. -/
namespace Fto.Construct23.MultiTritSuffix
open Fto Fto.Algebra Fto.Fibre
open Fto.Construct23.CheckerSideSwap Fto.Construct23.ElevenBlocks
open Fto.Construct23.WeakSliceFiber Fto.Construct23.WeakSliceCore
open Fto.Construct23.SliceSymmetry Fto.Construct23.ArrivalUnion
open Fto.Construct23.FullBPhysical

set_option maxRecDepth 100000
set_option maxHeartbeats 0

private theorem partition : ∀ j : Site, 24 ≤ j.val →
    (∃ k : Tip, pull tail j = bTip 2 k) ∨
    (∃ f : Fin 4, ∃ k : Fin 3, pull tail j = bRing f k) ∨
    (∃ f : Fin 4, ∃ k : Fin 3, pull tail j = edgeRing f k) ∨
    (∀ m : Shift, src (bmove m) (pull tail j) = pull tail j) := by
  decide +kernel

private theorem fixed_read (w : List Shift) (s : State) (i : Site)
    (h : ∀ m : Shift, src (bmove m) i = i) :
    run s (w.map bmove) i = s i := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step s (bmove m)) (w.map bmove) i = s i
    rw [ih]
    exact congrArg s (h m)

/-- Outside the tip orbit, equal trits imply equal physical readings,
    regardless of the corner action. -/
theorem off (u v : List Shift) (he : eWord u = eWord v)
    (j : Site) (hj : 24 ≤ j.val)
    (hn : ¬ ∃ k : Tip, pull tail j = bTip 2 k) :
    state (u.map bmove) j = state (v.map bmove) j := by
  change run (frame 1) (head ++ (u.map bmove ++ tail)) j =
    run (frame 1) (head ++ (v.map bmove ++ tail)) j
  simp only [run_append]
  rw [read_pull (run (run (frame 1) head) (u.map bmove)) tail j,
      read_pull (run (run (frame 1) head) (v.map bmove)) tail j]
  rcases partition j hj with hk | ⟨f,k,hk⟩ | ⟨f,k,hk⟩ | hk
  · exact (hn hk).elim
  · rw [hk, WeakSliceCore.rings, WeakSliceCore.rings, he]
  · rw [hk, edge_ring, edge_ring, he]
  · rw [fixed_read _ _ _ hk, fixed_read _ _ _ hk]

/-- A concrete B word supplies the trit; the full B diameter supplies
    every corner at cost eleven, even if the control word is longer. -/
theorem reading (v : List Shift) (c : Shell.Index) (j : Site)
    (hj : 24 ≤ j.val) (hn : ¬ ∃ k : Tip, pull tail j = bTip 2 k) :
    FullBPhysical.point (c,eWord v) j = state (v.map bmove) j :=
  off _ _ (wordAt_spec c (eWord v)).2.2 j hj hn

private theorem bounded_after {s : State} {n : Nat} (h : within s n)
    (w : List Move) : within (run s w) (w.length + n) := by
  obtain ⟨v,hv,hg⟩ := h
  refine ⟨back w ++ v, ?_, ?_⟩
  · rw [List.length_append, back_length]
    omega
  · rw [run_append, ArrivalUnion.undo]
    exact hg

theorem priced (v : List Shift) (w : List Move) (c : Shell.Index) :
    legal (run (FullBPhysical.point (c,eWord v)) w) ∧
    within (run (FullBPhysical.point (c,eWord v)) w) (w.length + 16) :=
  ⟨legal_run (point_bound _).1 w, bounded_after (point_bound _).2 w⟩

/-- The twelve selected colors can be checked on a single control word.
    The safety hypothesis keeps each read off the core-sensitive tips. -/
theorem slice (v : List Shift) (w : List Move)
    (safe : ∀ j : Fin 12, 24 ≤ (pull w (slot j)).val ∧
      ¬ ∃ k : Tip, pull tail (pull w (slot j)) = bTip 2 k)
    (control : inSlice (run (state (v.map bmove)) w)) (c : Shell.Index) :
    inSlice (run (FullBPhysical.point (c,eWord v)) w) := by
  intro j
  have h := reading v c (pull w (slot j)) (safe j).1 (safe j).2
  have hc := control j
  rw [read_pull] at hc
  rw [read_pull]
  exact h.trans hc

def controls : List (List Shift × List Move) :=
  [([5, 7], [0, 6, 8, 6, 12]), ([], [12, 15, 9, 7, 1]), ([4, 5], [3, 4, 9, 12, 1]), ([4, 5], [12, 0, 12, 8, 12]), ([1], [2, 4, 2, 4, 7]), ([4, 7, 6], [2, 12, 0, 4, 1]), ([4, 7, 2], [2, 3, 12, 0, 1]), ([4, 5], [4, 11, 9, 4, 1]), ([], [13, 2, 13, 14, 13]), ([4], [11, 12, 13, 2, 5]), ([1, 3], [15, 10, 14, 15, 2]), ([6], [12, 2, 8, 1, 0]), ([6], [12, 0, 5, 8, 2]), ([6], [2, 7, 8, 1, 0]), ([5, 3], [10, 4, 14, 2, 14]), ([5, 3], [10, 12, 14, 2, 14]), ([5, 3], [10, 14, 15, 2, 14]), ([5, 3], [10, 7, 14, 2, 14]), ([0, 5, 2], [0, 5, 1, 2, 13]), ([4, 5], [12, 1, 11, 9, 12]), ([0, 5], [11, 12, 8, 3, 0]), ([0, 5], [4, 1, 3, 9, 4]), ([4, 5], [11, 8, 11, 0, 4]), ([0, 5, 3], [5, 10, 6, 12, 13]), ([5, 7], [12, 2, 12, 10, 4]), ([1, 7], [2, 12, 2, 4, 15]), ([4, 5, 2], [9, 8, 4, 15, 9]), ([5, 3], [10, 4, 6, 2, 14]), ([5, 3], [10, 6, 12, 2, 14]), ([5, 3], [10, 6, 15, 2, 14]), ([5, 3], [10, 6, 7, 2, 14]), ([0, 5, 7, 2], [0, 1, 2, 14, 13]), ([1, 7], [10, 7, 9, 7, 1]), ([1, 3], [5, 0, 14, 10, 13]), ([1], [5, 6, 5, 10, 5]), ([1], [13, 6, 5, 10, 15]), ([1], [15, 1, 12, 9, 15]), ([1], [10, 9, 7, 1, 15]), ([0, 1, 3], [5, 12, 0, 10, 13]), ([5, 6], [13, 2, 14, 10, 5]), ([5, 7], [9, 10, 15, 2, 1]), ([4, 5, 3, 2], [9, 8, 15, 9, 15]), ([5, 7, 2], [4, 13, 0, 5, 12]), ([5, 6], [2, 5, 14, 13, 10]), ([5, 3], [13, 6, 5, 7, 14]), ([5, 3], [10, 4, 15, 2, 14]), ([5, 3], [10, 4, 7, 2, 14]), ([5, 3], [10, 12, 15, 2, 14]), ([5, 6], [9, 10, 4, 2, 1]), ([5, 3], [10, 7, 12, 2, 14]), ([5, 2], [5, 11, 13, 7]), ([5, 2], [5, 11, 13, 3, 7]), ([5, 2], [5, 11, 13, 7, 11]), ([], [12, 2, 7, 10, 15]), ([5, 6], [3, 7, 9, 11, 1]), ([5, 6], [11, 5, 11, 13, 7]), ([5], [3]), ([0, 5, 6], [3, 1, 11, 15, 9]), ([5, 2], [3, 1, 7, 9, 11]), ([5, 6], [5, 3, 1, 13, 9]), ([5, 2], [8, 2, 6, 10, 0]), ([5, 2], [10, 0, 4, 8, 2]), ([5, 6], [11, 1, 15, 9]), ([5], [11]), ([5, 2], [3, 1, 7, 9, 3]), ([5, 6], [11, 1, 15, 9, 11]), ([0, 5, 2], [11, 1, 7, 11, 9]), ([5, 2], [3, 1, 7, 9]), ([5, 6], [11, 1, 15, 9, 3]), ([5, 6], [1, 10, 12, 2, 9]), ([5, 3], [15, 13, 14, 5, 14]), ([0, 5, 2], [2, 6, 2, 0, 2]), ([5, 6], [2, 9, 0, 1, 10]), ([5, 3, 2], [4, 13, 11, 0, 5]), ([5, 7], [4, 0, 14, 8, 6]), ([6], [4, 2, 0, 12, 1]), ([4, 5, 3, 6], [4, 13, 10, 13, 2]), ([4, 5, 3, 6], [4, 10, 5, 2, 5]), ([0, 5, 3], [5, 12, 10, 12, 13]), ([0, 5], [0, 12, 8, 3, 4]), ([0, 5], [0, 12, 8, 4]), ([0, 5], [0, 12, 8, 4, 11]), ([1], [3, 15, 2, 15, 10]), ([0, 5], [3, 0, 4, 8, 4]), ([1], [11, 15, 2, 15, 10]), ([6], [0, 13, 15, 13, 8]), ([5, 3], [4, 8, 4, 0, 12]), ([], [4, 1, 12, 9, 4]), ([], [7, 1, 4, 9, 7]), ([1, 3], [1, 0, 1, 3, 1]), ([5, 3], [1, 8, 12, 0, 9]), ([], [2, 14, 15, 10, 7]), ([], [15, 10, 4, 2, 12]), ([], [2, 3, 15, 10, 15]), ([], [2, 15, 10, 15]), ([], [2, 11, 15, 10, 15])]

def item (i : Fin 96) := controls.getD i.val ([],[])
def edgeSite (j : Fin 12) : Site := Fin.ofNat 60 (24 + j.val)
def edgeRead (s : State) := fun j => s (edgeSite j)
def controlState (i : Fin 96) := run (state ((item i).1.map bmove)) (item i).2
noncomputable def endpoint (i : Fin 96) (c : Shell.Index) :=
  run (FullBPhysical.point (c,eWord (item i).1)) (item i).2

private theorem safe : ∀ (i : Fin 96) (j : Fin 12),
    24 ≤ (pull (item i).2 (slot j)).val ∧
      ¬ ∃ k : Tip, pull tail (pull (item i).2 (slot j)) = bTip 2 k := by
  decide +kernel

private theorem control_ok : ∀ i : Fin 96, inSlice (controlState i) := by
  unfold inSlice
  decide +kernel

private theorem edge_safe : ∀ (i : Fin 96) (j : Fin 12),
    24 ≤ (pull (item i).2 (edgeSite j)).val ∧
      ¬ ∃ k : Tip, pull tail (pull (item i).2 (edgeSite j)) = bTip 2 k := by
  decide +kernel

theorem edge_control (i : Fin 96) (c : Shell.Index) :
    edgeRead (endpoint i c) = edgeRead (controlState i) := by
  funext j
  have h := reading (item i).1 c (pull (item i).2 (edgeSite j))
    (edge_safe i j).1 (edge_safe i j).2
  change run (FullBPhysical.point _) _ _ = run (state _) _ _
  rw [read_pull, read_pull]
  exact h

/-- Physical edge encodings separate the new controls from the original
    81 translated families in the same fixed frame. -/
private def encode (r : Fin 12 → Nat) : Nat :=
  (List.finRange 12).foldr (fun j acc => r j + 64 * acc) 0

private def oldCodes : List Nat := [2169122558238871898016, 2169213193181370894240, 2169247251653554194336, 2021639262578705811360, 2021673321050889111456, 2174995252152963012252, 2172653380346730382938, 2169229236980167853985, 1800278324903466878880, 1800312383375650178976, 2174887165693085980896, 2169213755993886934938, 2172581322409111856736, 2390627624301527156634, 1800295807136068650909, 2027421321550297929372, 2025079449744065300058, 2021655306377502771105, 2027313235090420898016, 2021639825391221852058, 2025007391806446773856, 1806060383875058996892, 2169122558238871914270, 2179498851093155530656, 2169122558238871906332, 2180651773216069896096, 2179499977336592647776, 2169267799189363476384, 1803718512068826367578, 1800294368702263838625, 1884350946600896808864, 2542669125731339323296, 2174977800635584977120, 1805952297415181965536, 2175011859107768277216, 1800278887715982919578, 1803646454131207841376, 2172671957351610852960, 2172706015823794153056, 2174888009911807363296, 2169249503178356803488, 2021692756023623141274, 2169266686626288224154, 2021656692047634352029, 2538165539294903912349, 2021548627636206831390, 1800187689960967898910, 2031924920490490447776, 1810563982815251515296, 2021548627636206823452, 1800187689960967890972, 2033077842613404813216, 1811716904938165880736, 2031926046733927564896, 1810565109058688632416, 2021693868586698393504, 1800332930911459461024, 2031924903585398507424, 1810563983498050652064, 2026160335644715763616, 1804799375984612984736, 2027403870032919894240, 1806042932357680961760, 2027437928505103194336, 1806076990829864261856, 2025098026748945770080, 1803737089073706837600, 2025132085221129070176, 1803771147545890137696, 2027314079309142280416, 1805953141633903347936, 2021675572575691720608, 1800314634900452788128, 2174977800704406689436, 2175013548026448680604, 2172671957695192499802, 2172707142067281593946, 2169123683863900571553, 2169284969025554204577, 2169284969162994468762, 2169230644492490360730]
private def newCodes : List Nat := [2169194615832909584154, 2169231489054808590234, 2169230657820847097754, 2021656692042399860634, 2169213192975229790106, 1877542079354672658330, 1877542110628391782299, 1800295802737081567131, 2169123121193087002332, 1800330688041975150492, 2179499977405211219868, 2169229280479545800604, 2171571139157153953692, 2169086819575433672604, 2169213193181370902556, 2169247251653554202652, 2180651773216069904412, 2179498851093155538972, 2243053952911058765916, 2464378549808206301085, 1800313812737544013725, 1947887730149290788765, 1800295771958271657885, 2027437625113009039389, 2172581322752692196958, 2172672520507573282398, 2464414578058659219102, 2169213193181370910494, 2169247251653554210590, 2180651773216069912350, 2179498851093155546910, 1881036600118763984670, 2172651972834424399455, 2101100470939879352031, 2169121432342169265951, 2169122276626472773407, 2169123120982683928479, 2169283843262953695135, 2101206587007172466847, 2169122307550220764704, 2172653379728255104608, 2470178060231523800736, 1877485538547664807584, 2169122306802896455392, 2180652617434891917216, 2180742408158568892320, 2179589486035654526880, 2180776466630752192416, 2169123168811422173088, 2179623544507837826976, 2611845290463158716320, 2021549497700934076320, 2316697367700209780640, 2169265266052013868960, 1800188543179793221536, 2021549450076222769056, 2021548627636206815136, 2169210707734264399776, 2316695995501192267680, 1800188824379942356896, 1804797722036881704864, 1947725085711018608544, 2316694588334614628256, 1800187689960967882656, 2611843865500467972000, 2611842467127835871136, 2169139195301499094944, 2021548072738243332000, 2169120618159194621856, 2169123432694197110688, 2172582447965354207136, 1806004686735941683296, 2242910690464027232352, 2100053410142082668193, 2169230644629927487137, 2243018486583963825825, 1952482558103253784353, 1946717950517942523681, 2027419610712352085793, 1947815707731035015073, 2390537530317839648673, 1800241728761669470113, 2021549753261235488673, 2169122571429789943713, 1800188815585996556193, 2177191912967139608481, 2174887165761904810017, 2169230644629794572194, 2169123120982617081762, 2027313213178570446882, 2174887165761805457442, 2176040649872835724899, 2169123402457593268131, 2021548908973694502819, 2169122839576359585699, 1800187971298455570339]

private theorem old_link : ∀ a : Fin 81,
    encode (Fto.Construct23.MixedSliceTranslations.reference a) = oldCodes.getD a.val 0 := by
  unfold Fto.Construct23.MixedSliceTranslations.reference
  rw [Fto.Construct23.NativeSliceLink.control_link]
  decide +kernel

private theorem new_link : ∀ i : Fin 96,
    encode (edgeRead (controlState i)) = newCodes.getD i.val 0 := by
  decide +kernel

private theorem code_separated : ∀ (i : Fin 96) (a : Fin 81),
    newCodes.getD i.val 0 ≠ oldCodes.getD a.val 0 := by
  decide +kernel


private theorem separated : Function.Injective (fun i : Fin 96 => edgeRead (controlState i)) := by
  have h : ∀ i j : Fin 96, newCodes.getD i.val 0 = newCodes.getD j.val 0 → i = j := by
    decide +kernel
  intro i j he
  apply h
  exact (new_link i).symm.trans ((congrArg encode he).trans (new_link j))

theorem endpoint_injective : Function.Injective
    (fun z : Fin 96 × Shell.Index => endpoint z.1 z.2) := by
  rintro ⟨i,c⟩ ⟨j,d⟩ h
  have hij : i = j := separated
    ((edge_control i c).symm.trans ((congrArg edgeRead h).trans (edge_control j d)))
  subst j
  have hc : FullBPhysical.point (c,eWord (item i).1) =
      FullBPhysical.point (d,eWord (item i).1) := by
    have hh := congrArg (fun s => run s (back (item i).2)) h
    change run (run (FullBPhysical.point (c,eWord (item i).1)) (item i).2)
        (back (item i).2) =
      run (run (FullBPhysical.point (d,eWord (item i).1)) (item i).2)
        (back (item i).2) at hh
    simpa only [ArrivalUnion.undo] using hh
  exact Prod.ext rfl (congrArg Prod.fst (FullBPhysical.point_injective hc))

theorem endpoint_spec (i : Fin 96) (c : Shell.Index) :
    legal (endpoint i c) ∧ inSlice (endpoint i c) ∧ within (endpoint i c) 21 := by
  obtain ⟨hl,hw⟩ := priced (item i).1 (item i).2 c
  have len : ∀ i : Fin 96, (item i).2.length ≤ 5 := by decide +kernel
  exact ⟨hl,slice _ _ (safe i) (control_ok i) c, weaken hw (by have := len i; omega)⟩


theorem edges_agree (s : State) :
    edgeRead s = Fto.Construct23.MixedSliceTranslations.edgeRead s := by
  funext j
  have h : edgeSite j = Fto.Lower.LegalEdges.site j := by
    apply Fin.ext
    change (24 + j.val) % 60 = 24 + j.val
    have := j.isLt
    omega
  exact congrArg s h

theorem disjoint_baseline (i : Fin 96) (c : Shell.Index)
    (a : Fin 81) (d : Shell.Index) :
    endpoint i c ≠ Fto.Construct23.MixedSliceTranslations.point (a,d) := by
  intro h
  have he := congrArg edgeRead h
  rw [edge_control] at he
  have he' : edgeRead (controlState i) =
      Fto.Construct23.MixedSliceTranslations.reference a := by
    exact he.trans ((edges_agree _).trans
      (Fto.Construct23.MixedSliceTranslations.edge_point a d))
  exact code_separated i a ((new_link i).symm.trans
    ((congrArg encode he').trans (old_link a)))

/-- The new and old catalogues form a disjoint physical union. -/
noncomputable def combined :
    (Fin 96 × Shell.Index) ⊕ (Fin 81 × Shell.Index) → State
  | .inl x => endpoint x.1 x.2
  | .inr x => Fto.Construct23.MixedSliceTranslations.point x

theorem combined_injective : Function.Injective combined := by
  intro x y h
  cases x with
  | inl x =>
    cases y with
    | inl y => exact congrArg Sum.inl (endpoint_injective h)
    | inr y => exact (disjoint_baseline x.1 x.2 y.1 y.2 h).elim
  | inr x =>
    cases y with
    | inl y => exact (disjoint_baseline y.1 y.2 x.1 x.2 h.symm).elim
    | inr y =>
      exact congrArg Sum.inr (Fto.Construct23.MixedSliceTranslations.point_injective h)

theorem combined_spec (x : (Fin 96 × Shell.Index) ⊕ (Fin 81 × Shell.Index)) :
    legal (combined x) ∧ inSlice (combined x) ∧ within (combined x) 23 := by
  cases x with
  | inl x =>
    obtain ⟨hl,hs,hw⟩ := endpoint_spec x.1 x.2
    exact ⟨hl,hs,weaken hw (by decide)⟩
  | inr x => exact Fto.Construct23.MixedSliceTranslations.point_bound x

#print axioms off
#print axioms slice
#print axioms endpoint_injective
#print axioms endpoint_spec
#print axioms disjoint_baseline
#print axioms combined_injective
#print axioms combined_spec
end Fto.Construct23.MultiTritSuffix
