import Fto.Projection
import Fto.Lower.BalancedIndex

/-! Every legal state has the required multiplicities on both centre palettes. -/
namespace Fto.Lower.LegalCentrePalettes
open Fto Fto.Projection

def sites (b : Bool) : List Site :=
  (List.finRange 60).filter (fun i => decide (centre b i))

set_option maxHeartbeats 8000000

theorem sites_permuted : ∀ b m, ((sites b).map (src m)).Perm (sites b) := by
  decide +kernel

theorem sites_length : ∀ b, (sites b).length = 12 := by decide +kernel

theorem palette_run (b : Bool) (s : State) (w : List Move) :
    ((sites b).map (run s w)).Perm ((sites b).map s) := by
  induction w generalizing s with
  | nil => exact .refl _
  | cons m w ih =>
    have h := ih (step s m)
    have p := (sites_permuted b m).map s
    rw [List.map_map] at p
    exact h.trans p

theorem legal_palette {s : State} (hs : legal s) (b : Bool) :
    ((sites b).map s).Perm ((sites b).map solved) := by
  obtain ⟨w, rfl⟩ := hs
  exact palette_run b solved w

theorem legal_count {s : State} (hs : legal s) (b : Bool) (colour : Nat) :
    ((sites b).map s).count colour = ((sites b).map solved).count colour :=
  (legal_palette hs b).count_eq colour

/-- Site order and colour labels used by the native centre unranker. -/
def nativeSites (b : Bool) : List Site :=
  if b then [45,46,47,48,49,50,54,55,56,57,58,59]
  else [36,37,38,39,40,41,42,43,44,51,52,53]

def colourValue (b : Bool) (x : Fin 4) : Nat :=
  if b then
    if x = 0 then 39 else if x = 1 then 40 else if x = 2 then 42 else 43
  else if x = 0 then 36 else if x = 1 then 37 else if x = 2 then 38 else 41

def colourIndex (b : Bool) (v : Nat) : Fin 4 :=
  if v = colourValue b 0 then 0 else if v = colourValue b 1 then 1
  else if v = colourValue b 2 then 2 else 3

theorem native_sites_perm : ∀ b, (nativeSites b).Perm (sites b) := by
  decide +kernel

theorem native_palette {s : State} (hs : legal s) (b : Bool) :
    ((nativeSites b).map s).Perm ((nativeSites b).map solved) :=
  ((native_sites_perm b).map s).trans
    ((legal_palette hs b).trans (((native_sites_perm b).map solved).symm))

theorem native_balanced {s : State} (hs : legal s) (b : Bool) :
    Fto.Lower.BalancedIndex.Balanced
      ((nativeSites b).map (fun i => colourIndex b (s i))) := by
  have p := (native_palette hs b).map (colourIndex b)
  rw [List.map_map, List.map_map] at p
  change ((nativeSites b).map (fun i => colourIndex b (s i))).Perm
    ((nativeSites b).map (fun i => colourIndex b (solved i))) at p
  have len : ∀ b, (nativeSites b).length = 12 := by decide +kernel
  have cnt : ∀ (b : Bool) (x : Fin 4),
      ((nativeSites b).map (fun i => colourIndex b (solved i))).count x =
        Fto.Lower.BalancedEnumeration.tup 3 3 3 3 x := by decide +kernel
  exact ⟨by simpa using len b, fun x => (p.count_eq x).trans (cnt b x)⟩

theorem native_value {s : State} (hs : legal s) (b : Bool)
    (i : Site) (hi : i ∈ nativeSites b) :
    colourValue b (colourIndex b (s i)) = s i := by
  have ok : ∀ (b : Bool) (i : Site), i ∈ nativeSites b →
      colourValue b (colourIndex b (solved i)) = solved i := by decide +kernel
  have hm : s i ∈ (nativeSites b).map solved :=
    (native_palette hs b).mem_iff.mp (List.mem_map.mpr ⟨i,hi,rfl⟩)
  obtain ⟨j,hj,he⟩ := List.mem_map.mp hm
  rw [← he]
  exact ok b j hj

def paletteRank (s : State) (hs : legal s) (b : Bool) : Fin 369600 :=
  Fto.Lower.BalancedIndex.encode _ (native_balanced hs b)

/-- Equal ranks identify all physical centre stickers of the palette. -/
theorem paletteRank_injective {s t : State} (hs : legal s) (ht : legal t) (b : Bool)
    (h : paletteRank s hs b = paletteRank t ht b) :
    ∀ i ∈ nativeSites b, s i = t i := by
  have eq : (nativeSites b).map (fun i => colourIndex b (s i)) =
      (nativeSites b).map (fun i => colourIndex b (t i)) := by
    have e := congrArg Fto.Lower.BalancedIndex.decode h
    unfold paletteRank at e
    simpa only [Fto.Lower.BalancedIndex.decode_encode] using e
  intro i hi
  have hc := List.map_inj_left.mp eq i hi
  exact (native_value hs b i hi).symm.trans
    ((congrArg (colourValue b) hc).trans (native_value ht b i hi))

theorem paletteRank_eq {s t : State} (hs : legal s) (ht : legal t) (b : Bool)
    (h : ∀ i ∈ nativeSites b, s i = t i) :
    paletteRank s hs b = paletteRank t ht b := by
  have e : (nativeSites b).map (fun i => colourIndex b (s i)) =
      (nativeSites b).map (fun i => colourIndex b (t i)) :=
    List.map_congr_left (fun i hi => congrArg (colourIndex b) (h i hi))
  unfold paletteRank
  simp only [e]

end Fto.Lower.LegalCentrePalettes
#print axioms Fto.Lower.LegalCentrePalettes.legal_count
