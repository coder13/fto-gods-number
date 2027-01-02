import MiniCover
import Fto.ColourKeys

namespace Fto.Construct23.MiniCover
open Fto Fto.Construct23.ElevenBlocks
open Fto.Construct23.CheckerSideSwap
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

private theorem pairs_complete (xs : List Site) (b c : Site)
    (hb : b ∈ xs) (hc : c ∈ xs) (hne : b ≠ c) :
    (b,c) ∈ pairs xs ∨ (c,b) ∈ pairs xs := by
  induction xs with
  | nil => simp at hb
  | cons a xs ih =>
    rcases List.mem_cons.mp hb with h|h
    · subst b
      have hc' : c ∈ xs := (List.mem_cons.mp hc).resolve_left (Ne.symm hne)
      exact Or.inl (List.mem_append.mpr (Or.inl (List.mem_map.mpr ⟨c,hc',rfl⟩)))
    · rcases List.mem_cons.mp hc with h'|h'
      · subst c
        exact Or.inr (List.mem_append.mpr (Or.inl (List.mem_map.mpr ⟨b,h,rfl⟩)))
      · exact (ih h h').imp (fun q => List.mem_append.mpr (Or.inr q))
          (fun q => List.mem_append.mpr (Or.inr q))

private theorem two {α : Type} (l : List α) (h : l.length = 2) :
    ∃ b c, l = [b,c] := by
  cases l with
  | nil => simp at h
  | cons b l =>
    cases l with
    | nil => simp at h
    | cons c l =>
      cases l with
      | nil => exact ⟨b,c,rfl⟩
      | cons d l => simp at h

private def count (x : State) (a : Site) (xs : List Site) :=
  xs.countP (fun j => x j == x a)

private theorem build (x : State) (n : Nat) (xs : List Site)
    (nd : xs.Nodup) (len : xs.length = 3*n)
    (bal : ∀ i ∈ xs, count x i xs = 3) :
    ∃ p ∈ parts n xs, ∀ t ∈ p, ∀ a ∈ t, ∀ b ∈ t, x a = x b := by
  induction n generalizing xs with
  | zero => exact ⟨[],by simp [parts],by simp⟩
  | succ n ih =>
    cases xs with
    | nil => simp at len
    | cons a as =>
      have ca : (as.filter (fun j => x j == x a)).length = 2 := by
        have h := bal a (by simp)
        unfold count at h
        rw [List.countP_cons] at h
        simp only [beq_self_eq_true, ↓reduceIte] at h
        rw [List.countP_eq_length_filter] at h
        omega
      obtain ⟨b,c,hbc⟩ := two _ ca
      have hb : b ∈ as ∧ x b = x a := by
        have h : b ∈ as.filter (fun j => x j == x a) := by rw [hbc]; simp
        simpa only [List.mem_filter, beq_iff_eq] using h
      have hc : c ∈ as ∧ x c = x a := by
        have h : c ∈ as.filter (fun j => x j == x a) := by rw [hbc]; simp
        simpa only [List.mem_filter, beq_iff_eq] using h
      have ne : b ≠ c := by
        intro e
        subst c
        have nd' := (List.nodup_cons.mp nd).2
        have ndc : [b,b].Nodup := by
          rw [← hbc]
          exact List.filter_sublist.nodup nd'
        simp at ndc
      have finish (b c : Site) (hb : b ∈ as) (hc : c ∈ as) (ne : b ≠ c)
          (xb : x b = x a) (xc : x c = x a) (pair : (b,c) ∈ pairs as) :
          ∃ p ∈ parts (n+1) (a::as), ∀ t ∈ p, ∀ i ∈ t, ∀ j ∈ t, x i = x j := by
        let rest := (as.erase b).erase c
        have hc' : c ∈ as.erase b := (List.mem_erase_of_ne (Ne.symm ne)).mpr hc
        have perm : (a::as).Perm (a::b::c::rest) :=
          List.Perm.cons a ((List.perm_cons_erase hb).trans
            (List.Perm.cons b (List.perm_cons_erase hc')))
        have nd' : rest.Nodup := by
          have h := (perm.nodup_iff.mp nd)
          exact (List.nodup_cons.mp (List.nodup_cons.mp (List.nodup_cons.mp h).2).2).2
        have len' : rest.length = 3*n := by
          have h := perm.length_eq
          simp only [List.length_cons] at h
          simp only [List.length_cons] at len
          omega
        have bal' : ∀ i ∈ rest, count x i rest = 3 := by
          intro i hi
          have hi' : i ∈ a::as := perm.mem_iff.mpr (by simp [hi])
          have h := (perm.countP_eq (fun j => x j == x i))
          change count x i (a::as) = count x i (a::b::c::rest) at h
          rw [bal i hi'] at h
          by_cases e : x i = x a
          · simp [count, xb, xc, e] at h
            exact False.elim ((h i hi) e)
          · simpa [count, List.countP_cons, xb, xc, Ne.symm e] using h.symm
        obtain ⟨p,hp,hcol⟩ := ih rest nd' len' bal'
        refine ⟨[a,b,c]::p, ?_, ?_⟩
        · exact List.mem_flatMap.mpr ⟨(b,c),pair,List.mem_map.mpr ⟨p,hp,rfl⟩⟩
        · intro t ht i hi j hj
          rcases List.mem_cons.mp ht with h|h
          · subst t
            simp only [List.mem_cons, List.not_mem_nil, or_false] at hi hj
            rcases hi with rfl|rfl|rfl <;> rcases hj with rfl|rfl|rfl <;> simp_all
          · exact hcol t h i hi j hj
      rcases pairs_complete as b c hb.1 hc.1 ne with h|h
      · exact finish b c hb.1 hc.1 ne hb.2 hc.2 h
      · exact finish c b hc.1 hb.1 (Ne.symm ne) hc.2 hb.2 h

/-- The twelve sites used by the library are preserved by every turn. -/
private theorem sites_step : ∀ m : Move, (sites.map (src m)).Perm sites := by
  decide +kernel

private theorem sites_run (w : List Move) (x : State) :
    (sites.map (run x w)).Perm (sites.map x) := by
  induction w generalizing x with
  | nil => exact .refl _
  | cons m w ih =>
    refine (ih (step x m)).trans ?_
    have h := (sites_step m).map x
    rw [List.map_map] at h
    exact h

private def palette : List Nat := [36,36,36,37,37,37,38,38,38,41,41,41]

private theorem frame_sites : ∀ r : Fin 12, (sites.map (frame r)).Perm palette := by
  decide +kernel

private theorem from_palette (x : State) (h : (sites.map x).Perm palette) : Pattern x := by
  have counts : ∀ i ∈ sites, count x i sites = 3 := by
    intro i hi
    have mem : x i ∈ palette := h.mem_iff.mp (List.mem_map.mpr ⟨i,hi,rfl⟩)
    have hp : ∀ v ∈ palette, palette.countP (fun t => t == v) = 3 := by
      decide +kernel
    have eq := h.countP_eq (fun t => t == x i)
    rw [List.countP_map, hp _ mem] at eq
    exact eq
  obtain ⟨p,hp,hc⟩ := build x 4 sites (by decide +kernel) (by decide +kernel) counts
  exact ⟨p,hp,hc⟩

theorem frame_pattern (r : Fin 12) (w : List Move) : Pattern (run (frame r) w) :=
  from_palette _ ((sites_run w _).trans (frame_sites r))

/-- Physical version of the finite cover. The selected entrance depends on
    the head endpoint and is valid for every B continuation. -/
theorem covered_frame (r : Fin 12) (head : List Move) (hh : head.length ≤ 9) :
    ∃ i : Fin 129, ∀ w : List Move, (∀ m ∈ w, onB m) →
      within (run (run (run (frame r) head) (MiniLibrary.rule i).u) w) 23 :=
  covered r head hh (frame_pattern r head)

#print axioms covered_frame
end Fto.Construct23.MiniCover
