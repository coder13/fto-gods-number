import Fto.Lower.GlobalFrontierOverlap

/-! Threshold counting for independently chosen routes, and a one-sided
count from occupied bins. These are counting lemmas. The search supplies
the finite lists, transport maps, and numerical histograms. -/
namespace Fto.Lower.GlobalFrontierAdaptive
open Fto.Lower.GlobalFrontierOverlap

variable {α β γ : Type}

private theorem permSum {as bs : List Nat} (p : as.Perm bs) : as.sum = bs.sum := by
  induction p with
  | nil => rfl
  | cons _ _ ih => simp [ih]
  | swap => simp only [List.sum_cons]; omega
  | trans _ _ h t => exact h.trans t

theorem permute (xs : List β) (p : β → β) (hp : (xs.map p).Perm xs)
    (h : β → Nat) (k : Nat) :
    above xs (fun e => h (p e)) k = above xs h k := by
  have eq := permSum (hp.map (fun e => if k < h e then 1 else 0))
  simpa [above, total, Function.comp_def] using eq

def volume (rows : List α) (edges : List β) (f : α → β → Nat) (k : Nat) :=
  total rows (fun r => above edges (f r) k)

theorem layers (rows : List α) (edges : List β) (f : α → β → Nat) (n : Nat)
    (bound : ∀ r e, f r e ≤ n) :
    count rows edges f = levels n (volume rows edges f) := by
  induction rows with
  | nil =>
    have z : ∀ m, levels m (fun _ => 0) = 0 := by
      intro m
      induction m <;> simp_all [levels]
    exact (z n).symm
  | cons x xs ih =>
    change total edges (f x) + count xs edges f = _
    rw [layer_cake edges (f x) n (bound x), ih]
    clear ih bound
    induction n with
    | zero => rfl
    | succ n ih =>
      simp only [levels]
      change _ = _ + (above edges (f x) n + volume xs edges f n)
      omega

/-- The edge permutation may depend arbitrarily on the starting
centre assignment. The height function is the selected home profile. -/
theorem adaptive (rows : List α) (edges : List β) (p : α → β → β)
    (hp : ∀ r, (edges.map (p r)).Perm edges)
    (a h c : α → β → Nat) (n : Nat)
    (bound : ∀ r e, c r e ≤ n)
    (left : ∀ r e, c r e ≤ a r e)
    (right : ∀ r e, c r e ≤ h r (p r e)) :
    count rows edges c ≤ levels n (fun k =>
      min (volume rows edges a k) (volume rows edges h k)) := by
  rw [layers rows edges c n bound]
  apply level_mono
  intro k
  apply Nat.le_min.mpr
  constructor
  · exact mono rows fun r => up edges (left r) k
  · apply mono rows
    intro r
    rw [← permute edges (p r) (hp r) (h r) k]
    exact up edges (right r) k

private theorem unmap (xs : List β) (index : β → γ) (h : (xs.map index).Nodup) :
    xs.Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp only [List.map_cons, List.nodup_cons] at h
    exact List.nodup_cons.mpr ⟨fun hx => h.1 (List.mem_map_of_mem hx), ih h.2⟩

/-- A deterministic bin index need not be injective. Pick one supplied
witness for every occupied bin. Distinct bins yield distinct positions. -/
theorem occupied (bins : List γ) (hb : bins.Nodup)
    (index : β → γ) (witness : γ → β)
    (ok : ∀ b ∈ bins, index (witness b) = b)
    (valid : β → Prop) (hv : ∀ b ∈ bins, valid (witness b)) :
    ∃ xs : List β, xs.Nodup ∧ xs.length = bins.length ∧ ∀ x ∈ xs, valid x := by
  refine ⟨bins.map witness, ?_, List.length_map _, ?_⟩
  · have eq : (bins.map witness).map index = bins := by
      rw [List.map_map]
      exact (List.map_congr_left (f := index ∘ witness) (g := id)
        (fun b h => ok b h)).trans (List.map_id _)
    apply unmap _ index
    rwa [eq]
  · intro x hx
    obtain ⟨b, h, rfl⟩ := List.mem_map.mp hx
    exact hv b h

/-- Two banks for one centre assignment. If more than 2k corner rows
survive on an edge, one of the two banks has more than k there. -/
theorem merged (xs : List β) (p q : β → β)
    (hp : (xs.map p).Perm xs) (hq : (xs.map q).Perm xs)
    (a b c : β → Nat) (bound : ∀ e, c e ≤ a (p e) + b (q e)) (n : Nat) :
    above xs c n ≤ above xs a (n/2) + above xs b (n/2) := by
  rw [← permute xs p hp a, ← permute xs q hq b]
  clear hp hq
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x xs ih =>
    have := bound x
    simp only [above,total,List.map_cons,List.sum_cons] at ih ⊢
    split <;> split <;> split <;> omega

/-- Assemble the two kinds of centre rows. The envelope bounds the
tail of either individual route, including the one-route case.
The one-route rows can use their exact profiles as the envelope. -/
theorem mixed (rows : List α) (edges : List β)
    (base common : α → β → Nat) (n : Nat)
    (left : ∀ r e, common r e ≤ base r e)
    (bound : ∀ r e, common r e ≤ n)
    (envelope : α → Nat → Nat)
    (right : ∀ r k, above edges (common r) k ≤ envelope r k) :
    count rows edges common ≤ levels n (fun k =>
      min (volume rows edges base k) (total rows fun r => envelope r k)) := by
  rw [layers rows edges common n bound]
  apply level_mono
  intro k
  exact Nat.le_min.mpr ⟨mono rows (fun r => up edges (left r) k),
    mono rows (fun r => right r k)⟩

/-- Final arithmetic conditional on the native inputs. Work with
oriented states and allow twelve orientations per physical position. -/
theorem conditional_total (a b common physical : Nat)
    (ha : 12 * 11299119218650672 ≤ a)
    (hb : 12 * 96989959422372865 ≤ b)
    (hc : common ≤ 12 * 7715101916286920)
    (hu : a + b ≤ 12 * physical + common) :
    100573976724736617 ≤ physical := by omega

/-- The two simultaneous capacity requirements give a lower bound
on the number of intermediate orbits. The numerical ceiling on each
orbit is a hypothesis supplied by the native ranking and recount. -/
theorem midpoint_count (chosen : List α) (all four : α → Nat)
    (full : 31408133379194880000000 ≤ total chosen all)
    (rare : 4 * 132434362368000 ≤ total chosen four)
    (bound : ∀ i ∈ chosen,
      all i + 59290000 * four i ≤ 323117371772282179920) :
    195 ≤ chosen.length := by
  have add : total chosen all + 59290000 * total chosen four ≤
      323117371772282179920 * chosen.length := by
    clear full rare
    induction chosen with
    | nil => exact Nat.le_refl _
    | cons x xs ih =>
      have h := bound x (by simp)
      have t := ih (fun i hi => bound i (by simp [hi]))
      change all x + total xs all + 59290000 * (four x + total xs four) ≤
        323117371772282179920 * (xs.length + 1)
      omega
  omega

#print axioms midpoint_count
#print axioms adaptive
#print axioms occupied
#print axioms merged
#print axioms mixed
#print axioms conditional_total
end Fto.Lower.GlobalFrontierAdaptive
