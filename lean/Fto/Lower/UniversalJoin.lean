import Fto.Lower.MixedPrefix
import Fto.Lower.MixedCount

/-! The right set is independent of the input. There are no graph, BFS
or lookup assumptions in the implication from a short word to a meeting.
The two finite sets still have to be compared to exclude a target. -/
namespace Fto.Lower.UniversalJoin
open Orbit LiftedFrames MixedPrefix MixedLift
set_option maxHeartbeats 60000000

def Back (w : List Move) := w.length ≤ 2 ∨ (Retain w ∧ 3 ≤ w.length ∧ w.length ≤ 12)
def Front (s x : State) :=
  x = s ∨ ∃ t w, Labels s t ∧ Retain w ∧ w.length = 11 ∧ run t w = x

private theorem solvedImage {u v : LiftedJoin.Map} (h : Image u v) :
    Related (solved ∘ u) (solved ∘ v) := by
  induction h with
  | start => exact .start rfl
  | change k _ ih => rw [solved_exchange]; exact .change k ih

private theorem fromFrame (r : Fin 12) : Related (frame r) solved := by
  obtain ⟨a,h⟩ := (by decide +kernel : ∀ r : Fin 12, ∃ a : Fin 12, ∀ j,
      Symmetry.act (a,0) solved j = frame r j) r
  have eq : Symmetry.act (a,0) solved = frame r := funext h
  apply Fto.Lower.symm (s := solved) (by unfold Bounded; decide +kernel)
  rw [← eq]
  exact Symmetry.generated (by decide +kernel) _

private theorem motion {x y : State} (h : Related x y) (w : List Move) :
    ∃ z : List Move, z.length = w.length ∧ Related (run x w) (run y z) := by
  induction w generalizing x y with
  | nil => exact ⟨[],rfl,h⟩
  | cons m w ih =>
    obtain ⟨b,hb⟩ := TwoFronts.liftMove h m
    obtain ⟨z,l,e⟩ := ih hb
    exact ⟨b::z, by simp [l],e⟩

theorem backwards {x : State} (h : within x 12) :
    ∃ w, Back w ∧ Related x (run solved w) := by
  obtain ⟨u,le,r,eq⟩ := h
  have e : x = run (frame r) (undo u) := (run_eq _ _ _).mp eq
  obtain ⟨z,len,hz⟩ := motion (fromFrame r) (undo u)
  rw [← e] at hz
  rw [undo_length] at len
  obtain ⟨w,l,ew,n⟩ := normalize solved z
  rw [← ew] at hz
  by_cases small : w.length ≤ 2
  · exact ⟨w,.inl small,hz⟩
  obtain ⟨v,hv,lv,ev⟩ := representative w n (by omega)
  have pair := solvedImage ev
  rw [replay,replay] at pair
  exact ⟨v,.inr ⟨hv,by omega,by omega⟩,connect hz pair⟩

theorem forwards {s : State} (hs : Labels s s) (h : within s 23) :
    ∃ x, Front s x ∧ within x 12 := by
  obtain ⟨d,hd,least⟩ := minimum (P := within s) h
  have top := least 23 h
  by_cases short : d ≤ 12
  · exact ⟨s,.inl rfl,weaken hd short⟩
  obtain ⟨w,l,g⟩ := hd
  have low := least w.length ⟨w,Nat.le_refl _,g⟩
  have len : (w.take 11).length = 11 := by rw [List.length_take]; omega
  have rest : within (run s (w.take 11)) (d-11) := by
    refine ⟨w.drop 11,by rw [List.length_drop]; omega,?_⟩
    rw [← run_append,List.take_append_drop]
    exact g
  obtain ⟨v,t,hv,lv,ht,hit⟩ := shortestPrefix (by omega) hs rest
    (fun j hj h' => by have := least j h'; omega)
  exact ⟨_,.inr ⟨t,v,ht,hv,lv.trans len,rfl⟩,weaken hit (by omega)⟩

/-- A reusable necessary condition for every normalized target. A hash
collision gives only a candidate. No injectivity assumption is used. -/
theorem meeting {K : Type} (key : State → K)
    (invariant : ∀ k x, key (act k x) = key x)
    {s : State} (hs : Labels s s) (h : within s 23) :
    ∃ x w, Front s x ∧ Back w ∧ key x = key (run solved w) := by
  obtain ⟨x,hx,hit⟩ := forwards hs h
  obtain ⟨w,hw,e⟩ := backwards hit
  exact ⟨x,w,hx,hw,TwoFronts.Overlap.sameKey ⟨x,.start rfl,e⟩ key invariant⟩

def small : List (List Move) :=
  [] :: ((List.finRange 16).map fun a => [a]) ++
    ((List.finRange 16).flatMap fun a => (List.finRange 16).map fun b => [a,b])

def rightWords := small ++ MixedCount.range3to12

theorem rightSize : rightWords.length = 613937481551 := by
  rw [rightWords,List.length_append,MixedCount.sizeRange]
  decide +kernel

theorem backMem {w} (h : Back w) : w ∈ rightWords := by
  rcases h with h | ⟨r,lo,hi⟩
  · apply List.mem_append_left
    match w with
    | [] => simp [small]
    | [a] => simp [small]
    | [a,b] => simp [small]
    | a::b::c::xs => simp at h
  · exact List.mem_append_right _ (MixedCount.memRange r lo hi)

/-- For all legal inputs, use one common right filter. On the left the
unmoved start catches short solutions. The other probes use exactly
eleven moves, iterating only over the normalised images of the input. -/
theorem necessary {K : Type} (key : State → K)
    (invariant : ∀ k x, key (act k x) = key x)
    (stored : K → Prop)
    (built : ∀ w ∈ rightWords, stored (key (run solved w)))
    {s : State} (hs : legal s) (h : within s 23) :
    stored (key s) ∨ ∃ t w, Labels s t ∧ w ∈ MixedCount.entries 11 ∧
      stored (key (run t w)) := by
  obtain ⟨u,hu⟩ := normalizeStart hs
  have self : Labels u u := ⟨.start rfl,hu.2⟩
  have hit : within u 23 := Orbit.expand (fun _ e => e.symm ▸ h) _ hu.1
  obtain ⟨x,w,hx,hw,eq⟩ := meeting key invariant self hit
  have mem : stored (key x) := eq.symm ▸ built w (backMem hw)
  rcases hx with rfl | ⟨t,v,ht,hv,lv,rfl⟩
  · have e := TwoFronts.Overlap.sameKey (x := s) (y := x) ⟨s,.start rfl,hu.1⟩ key invariant
    exact .inl (e.symm ▸ mem)
  · have vm := MixedCount.mem hv
    rw [lv] at vm
    exact .inr ⟨t,v,⟨connect hu.1 ht.1,ht.2⟩,vm,mem⟩

theorem exclude23 {K : Type} (key : State → K)
    (invariant : ∀ k x, key (act k x) = key x)
    (stored : K → Prop)
    (built : ∀ w ∈ rightWords, stored (key (run solved w)))
    {s : State} (hs : legal s) (initial : ¬stored (key s))
    (absent : ∀ t, Labels s t → ∀ w ∈ MixedCount.entries 11, ¬stored (key (run t w))) :
    ¬within s 23 ∧ ¬upper 23 := by
  have no : ¬within s 23 := by
    intro h
    obtain ⟨t,w,ht,hw,hit⟩ := (necessary key invariant stored built hs h).resolve_left initial
    exact absent t ht w hw hit
  exact ⟨no,fun up => no (up s hs)⟩

#print axioms rightSize
#print axioms exclude23
end Fto.Lower.UniversalJoin
