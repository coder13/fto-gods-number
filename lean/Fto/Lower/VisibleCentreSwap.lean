import Fto.Lower.CenterThree
import Fto.Lower.LegalCentrePalettes

namespace Fto.Lower.VisibleCentreSwap
open CenterThree LegalCentrePalettes
set_option maxHeartbeats 2000000

theorem nodup : ∀ b, (nativeSites b).Nodup := by decide +kernel
theorem repeats : ∀ b, ∀ i ∈ nativeSites b,
    ((nativeSites b).map solved).count (solved i) = 3 := by
  decide +kernel

theorem duplicate {s : State} (hs : legal s) {b : Bool} {a : Site}
    (ha : a ∈ nativeSites b) : ∃ c ∈ nativeSites b, c ≠ a ∧ s c = s a := by
  have p := native_palette hs b
  obtain ⟨i,hi,e⟩ := List.mem_map.mp (p.mem_iff.mp (List.mem_map.mpr ⟨a,ha,rfl⟩))
  have n := p.count_eq (s a)
  rw [← e, repeats b i hi, e] at n
  apply Classical.byContradiction; intro no
  have h : ∀ j ∈ nativeSites b, (s j == s a) = (j == a) := by
    intro j hj
    by_cases eq : j = a
    · simp [eq]
    have ne : s j ≠ s a := fun h => no ⟨j,hj,eq,h⟩
    exact (beq_eq_false_iff_ne.mpr ne).trans (beq_eq_false_iff_ne.mpr eq).symm
  rw [List.count_eq_length_filter,List.filter_map,List.length_map] at n
  have f : ((fun v => v == s a) ∘ s) = (fun j => s j == s a) := rfl
  rw [f,List.filter_congr h,← List.count_eq_length_filter] at n
  have cap : ∀ t, ∀ i ∈ nativeSites t, (nativeSites t).count i = 1 := by decide +kernel
  have le := cap b a ha
  omega

theorem ordered {b : Bool} {a d c : Site} (ha : a ∈ nativeSites b)
    (hd : d ∈ nativeSites b) (hc : c ∈ nativeSites b)
    (ad : a < d) (ac : a < c) (dc : d ≠ c) :
    ∃ w : List Move, w.length ≤ 12 ∧ ∀ i, LocalMoveRelations.address w i = cycle (a,d,c) i := by
  have mem : (a,d,c) ∈ triples (nativeSites b) := by
    apply List.mem_flatMap.mpr
    refine ⟨a,ha,List.mem_flatMap.mpr ⟨d,hd,List.mem_filterMap.mpr ⟨c,hc,?_⟩⟩⟩
    simp [ad,ac,dc]
  apply three_cycle
  cases b
  · exact List.mem_append.mpr (.inl mem)
  · exact List.mem_append.mpr (.inr mem)

theorem rotate (a d c : Site) (ad : a ≠ d) (ac : a ≠ c) (_dc : d ≠ c) :
    cycle (a,d,c) = cycle (d,c,a) := by
  funext i
  simp only [cycle]
  split <;> split <;> grind

theorem swap {s : State} (hs : legal s) {b : Bool} {a d : Site}
    (ha : a ∈ nativeSites b) (hd : d ∈ nativeSites b) :
    ∃ w : List Move, w.length ≤ 12 ∧ ∀ i, run s w i =
      if i = a then s d else if i = d then s a else s i := by
  by_cases eq : s a = s d
  · refine ⟨[],by decide,?_⟩
    intro i
    change s i = _
    split <;> grind
  obtain ⟨c,hc,ca,e⟩ := duplicate hs ha
  have ad : a ≠ d := by grind
  have dc : d ≠ c := by grind
  have rot : ∃ w : List Move, w.length ≤ 12 ∧
      ∀ i, LocalMoveRelations.address w i = cycle (a,d,c) i := by
    by_cases h : a < d ∧ a < c
    · exact ordered ha hd hc h.1 h.2 dc
    rw [rotate a d c ad ca.symm dc]
    by_cases k : d < c
    · exact ordered hd hc ha k (by unfold Site at *; omega) ca
    rw [rotate d c a dc ad.symm ca]
    exact ordered hc ha hd (by unfold Site at *; omega) (by unfold Site at *; omega) ad
  obtain ⟨w,len,act⟩ := rot
  refine ⟨w,len,?_⟩
  intro i
  rw [LocalMoveRelations.run_apply,act]
  simp only [cycle]
  split <;> grind

theorem cancel (p x y : List Nat) (h : (p ++ x).Perm (p ++ y)) : x.Perm y := by
  induction p with
  | nil => exact h
  | cons a p ih => exact ih (List.Perm.cons_inv h)

theorem arrange {b : Bool} (target : State)
    (desired : ((nativeSites b).map target).Perm ((nativeSites b).map solved))
    (todo done : List Site) (layout : nativeSites b = done ++ todo)
    (s : State) (hs : legal s) (fixed : ∀ i ∈ done, s i = target i) :
    ∃ w : List Move, w.length ≤ 12 * todo.length ∧
      (∀ i ∈ nativeSites b, run s w i = target i) ∧
      (∀ i, i ∉ nativeSites b → run s w i = s i) := by
  induction todo generalizing done s with
  | nil =>
    refine ⟨[], by simp, ?_,fun _ _ => rfl⟩
    rw [List.append_nil] at layout
    rw [layout]
    exact fixed
  | cons a xs ih =>
    have hperm := (native_palette hs b).trans desired.symm
    rw [layout,List.map_append,List.map_append,List.map_congr_left fixed] at hperm
    have pp := cancel _ _ _ hperm
    have mem : target a ∈ (a::xs).map s := pp.mem_iff.mpr (by simp)
    obtain ⟨d,hd,ed⟩ := List.mem_map.mp mem
    obtain ⟨w,len,hw⟩ := swap hs (b:=b) (a:=a) (d:=d)
      (by rw [layout]; simp) (by rw [layout]; exact List.mem_append.mpr (.inr hd))
    have next : nativeSites b = (done ++ [a]) ++ xs := by simp [layout]
    have dis : ∀ i ∈ done, i ∉ a::xs := by
      have nd := nodup b
      rw [layout] at nd
      intro i hi hj
      exact (List.pairwise_append.mp nd).2.2 i hi i hj rfl
    have keep : ∀ i ∈ done ++ [a], run s w i = target i := by
      intro i hi
      rw [hw]
      rcases List.mem_append.mp hi with h | h
      · have na : i ≠ a := fun e => dis i h (by simp [e])
        have nd : i ≠ d := fun e => dis i h (e.symm ▸ hd)
        simp [na,nd,fixed i h]
      · simp at h
        simp [h,ed]
    obtain ⟨v,lv,hv,out⟩ := ih _ next _ (legal_run hs w) keep
    refine ⟨w ++ v, ?_,by rw [run_append]; exact hv,?_⟩
    · rw [List.length_append,List.length_cons]; omega
    · intro i hi
      have na : i ≠ a := fun e => hi (by simp [layout,e])
      have nd : i ≠ d := fun e => hi (by rw [layout,e]; exact List.mem_append.mpr (.inr hd))
      rw [run_append,out i hi,hw]
      simp [na,nd]

theorem palette {b : Bool} (s target : State) (hs : legal s)
    (desired : ((nativeSites b).map target).Perm ((nativeSites b).map solved)) :
    ∃ w : List Move, w.length ≤ 144 ∧
      (∀ i ∈ nativeSites b, run s w i = target i) ∧
      (∀ i, i ∉ nativeSites b → run s w i = s i) := by
  have size : ∀ t, (nativeSites t).length = 12 := by decide +kernel
  simpa only [size b] using arrange target desired (nativeSites b) [] rfl s hs (by simp)

#print axioms swap
#print axioms palette

theorem both (s target : State) (hs : legal s)
    (desired : ∀ b, ((nativeSites b).map target).Perm ((nativeSites b).map solved)) :
    ∃ w : List Move, w.length ≤ 288 ∧
      (∀ i : Site, 36 ≤ i.val → run s w i = target i) ∧
      (∀ i : Site, i.val < 36 → run s w i = s i) := by
  have zones : ∀ i : Site,
      (36 ≤ i.val ↔ i ∈ nativeSites false ∨ i ∈ nativeSites true) := by decide +kernel
  obtain ⟨u,lu,a,oa⟩ := palette s target hs (desired false)
  obtain ⟨v,lv,b,ob⟩ := palette _ target (legal_run hs u) (desired true)
  refine ⟨u ++ v, by rw [List.length_append]; omega, ?_, ?_⟩
  · intro i hi
    rw [run_append]
    by_cases h : i ∈ nativeSites true
    · exact b i h
    rw [ob i h]
    exact a i (((zones i).mp hi).resolve_right h)
  · intro i hi
    have h := mt (zones i).mpr (Nat.not_le.mpr hi)
    rw [run_append,ob i (fun t => h (.inr t)),oa i (fun t => h (.inl t))]

theorem legal_mix (s target : State) (hs : legal s)
    (desired : ∀ b, ((nativeSites b).map target).Perm ((nativeSites b).map solved))
    (fixed : ∀ i : Site, i.val < 36 → target i = s i) : legal target := by
  obtain ⟨w,_,hc,hf⟩ := both s target hs desired
  have eq : run s w = target := by
    funext i
    by_cases h : i.val < 36
    · exact (hf i h).trans (fixed i h).symm
    exact hc i (by omega)
  exact eq ▸ legal_run hs w

#print axioms both
#print axioms legal_mix
end Fto.Lower.VisibleCentreSwap
