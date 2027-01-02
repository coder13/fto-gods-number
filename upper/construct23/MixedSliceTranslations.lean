import FullBPhysical
import NativeSliceBody

/-! Eighty-one charged continuations of the literal selected-slice family.
    Edge readings separate the continuations. -/
namespace Fto.Construct23.MixedSliceTranslations
open Fto Fto.Fibre Fto.Algebra Fto.Lower Fto.Lower.LegalCoordinates
open Fto.Construct23.WeakSliceFiber Fto.Construct23.WeakSliceCore
open Fto.Construct23.CheckerSideSwap Fto.Construct23.ArrivalUnion

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def suffix (a : Fin 81) : List Move :=
  ([[],[10,4,2],[10,12,2],[3,10,4,2],[3,10,12,2],[6,8,4,0],[8,12,0,14],[9,7,1,4],[10,4,2,11],[10,11,12,2],[10,15,2,6],[12,9,15,1],[14,10,7,2],[0,12,9,8,9],[1,0,1,4,8],[3,6,8,4,0],[3,8,12,0,14],[3,9,7,1,4],[3,10,15,2,6],[3,12,9,15,1],[3,14,10,7,2],[6,8,4,0,11],[6,10,6,2,14],[6,10,7,2,14],[6,10,14,2,14],[6,10,15,2,14],[7,2,14,10,7],[7,10,4,2,7],[8,12,0,11,14],[9,7,1,4,11],[9,13,3,5,1],[9,13,11,5,1],[10,4,15,2,6],[10,11,15,2,6],[10,12,15,2,6],[11,12,9,15,1],[11,14,10,7,2],[14,10,4,7,2],[14,10,7,12,2],[15,2,6,10,15],[15,10,12,2,15],[0,12,9,8,9,3],[0,12,9,8,9,11],[1,0,1,4,8,3],[1,0,1,4,8,11],[6,10,6,2,14,3],[6,10,6,2,14,11],[6,10,7,2,14,3],[6,10,7,2,14,11],[6,10,14,2,14,3],[6,10,14,2,14,11],[6,10,15,2,14,3],[6,10,15,2,14,11],[7,2,14,10,7,3],[7,2,14,10,7,11],[7,10,4,2,7,3],[7,10,4,2,7,11],[9,13,3,5,1,3],[9,13,3,5,1,11],[9,13,11,5,1,3],[9,13,11,5,1,11],[10,4,15,2,6,3],[10,4,15,2,6,11],[10,12,15,2,6,3],[10,12,15,2,6,11],[14,10,4,7,2,3],[14,10,4,7,2,11],[14,10,7,12,2,3],[14,10,7,12,2,11],[15,2,6,10,15,3],[15,2,6,10,15,11],[15,10,12,2,15,3],[15,10,12,2,15,11],[6,8,4,0,10,4,2],[6,8,4,0,10,12,2],[8,12,0,14,10,4,2],[8,12,0,14,10,12,2],[9,7,1,4,10,4,2],[9,7,1,4,10,12,2],[12,9,15,1,10,4,2],[12,9,15,1,10,12,2]] : List (List Move)).getD a.val []

noncomputable def point (z : Fin 81 × Shell.Index) : State :=
  run (state (middle z.2)) (suffix z.1)

def edgeRead (s : State) : Fin 12 → Nat := LegalEdges.row s

def reference (a : Fin 81) : Fin 12 → Nat :=
  edgeRead (run (state controlMid) (suffix a))

private theorem edge_no_tip : ∀ j : Fin 12,
    ¬ ∃ k : Tip, pull tail (LegalEdges.site j) = bTip 2 k := by
  decide +kernel

private theorem edge_sends : ∀ (a : Fin 81) (j : Fin 12),
    ∃ k : Fin 12, pull (suffix a) (LegalEdges.site j) = LegalEdges.site k := by
  decide +kernel

private theorem slice_sends : ∀ (a : Fin 81) (j : Fin 12),
    ∃ k : Fin 12, pull (suffix a) (slot j) = slot k ∧ color k = color j := by
  decide +kernel

private theorem core_edges (c : Shell.Index) (j : Fin 12) :
    state (middle c) (LegalEdges.site j) = state controlMid (LegalEdges.site j) :=
  NativeSliceBody.core_off c (LegalEdges.site j) (by unfold LegalEdges.site; simp)
    (edge_no_tip j)

theorem edge_point (a : Fin 81) (c : Shell.Index) :
    edgeRead (point (a,c)) = reference a := by
  funext j
  obtain ⟨k,hk⟩ := edge_sends a j
  change run (state (middle c)) (suffix a) (LegalEdges.site j) =
    run (state controlMid) (suffix a) (LegalEdges.site j)
  rw [read_pull, read_pull, hk]
  exact core_edges c k

private def encode (r : Fin 12 → Nat) : Nat :=
  (List.finRange 12).foldr (fun j acc => r j + 64 * acc) 0

private def codes : List Nat := [2169122558238871898016,2169213193181370894240,2169247251653554194336,2021639262578705811360,2021673321050889111456,2174995252152963012252,2172653380346730382938,2169229236980167853985,1800278324903466878880,1800312383375650178976,2174887165693085980896,2169213755993886934938,2172581322409111856736,2390627624301527156634,1800295807136068650909,2027421321550297929372,2025079449744065300058,2021655306377502771105,2027313235090420898016,2021639825391221852058,2025007391806446773856,1806060383875058996892,2169122558238871914270,2179498851093155530656,2169122558238871906332,2180651773216069896096,2179499977336592647776,2169267799189363476384,1803718512068826367578,1800294368702263838625,1884350946600896808864,2542669125731339323296,2174977800635584977120,1805952297415181965536,2175011859107768277216,1800278887715982919578,1803646454131207841376,2172671957351610852960,2172706015823794153056,2174888009911807363296,2169249503178356803488,2021692756023623141274,2169266686626288224154,2021656692047634352029,2538165539294903912349,2021548627636206831390,1800187689960967898910,2031924920490490447776,1810563982815251515296,2021548627636206823452,1800187689960967890972,2033077842613404813216,1811716904938165880736,2031926046733927564896,1810565109058688632416,2021693868586698393504,1800332930911459461024,2031924903585398507424,1810563983498050652064,2026160335644715763616,1804799375984612984736,2027403870032919894240,1806042932357680961760,2027437928505103194336,1806076990829864261856,2025098026748945770080,1803737089073706837600,2025132085221129070176,1803771147545890137696,2027314079309142280416,1805953141633903347936,2021675572575691720608,1800314634900452788128,2174977800704406689436,2175013548026448680604,2172671957695192499802,2172707142067281593946,2169123683863900571553,2169284969025554204577,2169284969162994468762,2169230644492490360730]

private theorem code_link : ∀ a : Fin 81, encode (reference a) = codes.getD a.val 0 := by
  unfold reference
  rw [Fto.Construct23.NativeSliceLink.control_link]
  decide +kernel

theorem reference_injective : Function.Injective reference := by
  intro a b h
  have e : codes.getD a.val 0 = codes.getD b.val 0 :=
    (code_link a).symm.trans ((congrArg encode h).trans (code_link b))
  have sep : ∀ i j : Fin 81, codes.getD i.val 0 = codes.getD j.val 0 → i = j := by
    decide +kernel
  exact sep a b e

theorem point_injective : Function.Injective point := by
  rintro ⟨a,c⟩ ⟨b,d⟩ h
  have e : a = b := reference_injective
    ((edge_point a c).symm.trans ((congrArg edgeRead h).trans (edge_point b d)))
  subst b
  have f : c = d := SelectedTritLink.unique_core (TailImages.run_injective (suffix a) h)
  exact Prod.ext rfl f

theorem preserves_slice (a : Fin 81) {s : State} (hs : inSlice s) :
    inSlice (run s (suffix a)) := by
  intro j
  obtain ⟨k,hk,hc⟩ := slice_sends a j
  rw [read_pull, hk, hs, hc]

/-- Each continuation pays its actual length after the 16-turn B certificate. -/
theorem point_priced (z : Fin 81 × Shell.Index) :
    legal (point z) ∧ inSlice (point z) ∧
      within (point z) (16 + (suffix z.1).length) := by
  obtain ⟨a,c⟩ := z
  have h := covered _ (middle_onB c)
  obtain ⟨v,hv,hg⟩ := h.2
  refine ⟨legal_run h.1 _, preserves_slice a (middle_slice c),
    back (suffix a) ++ v, ?_, ?_⟩
  · change (back (suffix a) ++ v).length ≤ 16 + (suffix a).length
    rw [List.length_append, back_length]
    omega
  · change goal (run (run (state (middle c)) (suffix a)) (back (suffix a) ++ v))
    rw [run_append, ArrivalUnion.undo]
    exact hg

theorem point_bound (z : Fin 81 × Shell.Index) :
    legal (point z) ∧ inSlice (point z) ∧ within (point z) 23 := by
  obtain ⟨hl,hs,hw⟩ := point_priced z
  have cost : ∀ a : Fin 81, (suffix a).length ≤ 7 := by decide +kernel
  exact ⟨hl,hs,weaken hw (by have := cost z.1; omega)⟩

/-- Neither nonempty continuation is in the original full B orbit,
    including all 81 trits. This is a fixed-frame claim. -/
theorem outside_fullB (a : Fin 81) (ha : a ≠ 0) (c : Shell.Index) :
    ¬ ∃ v : List Shift, state (v.map bmove) = point (a,c) := by
  intro hv
  obtain ⟨d,hd⟩ := (FullBPhysical.slice_image _).1
    ⟨hv, (point_bound (a,c)).2.1⟩
  have he : reference 0 = reference a := by
    have e := (edge_point 0 d).symm
    change reference 0 = edgeRead (state (middle d)) at e
    exact e.trans ((congrArg edgeRead hd).trans (edge_point a c))
  exact ha (reference_injective he).symm

/-- Flatten the product without evaluating a list of physical states. -/
def index (i : Fin 933120) : Fin 81 × Shell.Index :=
  (⟨i.val / 11520, by have := i.isLt; omega⟩,
   ⟨i.val % 11520, by omega⟩)

theorem index_injective : Function.Injective index := by
  intro i j h
  have a := congrArg (fun z : Fin 81 × Shell.Index => z.1.val) h
  have b := congrArg (fun z : Fin 81 × Shell.Index => z.2.val) h
  change i.val / 11520 = j.val / 11520 at a
  change i.val % 11520 = j.val % 11520 at b
  apply Fin.ext
  omega

theorem family :
    (((List.finRange 933120).map (fun i => point (index i))).Nodup ∧
      ((List.finRange 933120).map (fun i => point (index i))).length = 933120) ∧
    ∀ i : Fin 933120, legal (point (index i)) ∧ inSlice (point (index i)) ∧
      within (point (index i)) 23 := by
  refine ⟨⟨Fto.Construct23.GuardCoreOrbit.distinct_images _ _
    (List.nodup_finRange _) (point_injective.comp index_injective),by simp⟩, ?_⟩
  exact fun i => point_bound _

/-- Access to any one of these charged continuations suffices for 23. -/
theorem access_23 {s : State} (hs : legal s) (w : List Move)
    (a : Symmetry.Index) (z : Fin 81 × Shell.Index)
    (hz : (suffix z.1).length + w.length ≤ 7)
    (he : Symmetry.act a (run s w) = point z) : within s 23 := by
  have h := (Fto.Construct23.SymmetryLegalTransfer.paired_transfer
    (legal_run hs w) a (16 + (suffix z.1).length)).2
  have hp := (point_priced z).2.2
  rw [← he] at hp
  exact prepend (h hp) (by omega)

#print axioms family
#print axioms access_23
#print axioms point_priced
#print axioms point_injective
#print axioms point_bound
#print axioms outside_fullB
end Fto.Construct23.MixedSliceTranslations
