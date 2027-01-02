import Fto.Lower.SharedCases

/-! Positive path join in six_sample.py. Both paths must start at
the actual translated pair. Equality of two bucket keys alone is not
a path. No orbit census or search completeness is used. -/
namespace Fto.Lower.SampleJoin
open Orbit
set_option maxHeartbeats 40000000

private def toZero : Fin 12 → List Generator
  | 1 => [0,0,1,0]
  | 2 => [0,1,0,0]
  | 3 => [1]
  | 4 => [0,0]
  | 5 => [0,0,1]
  | 6 => [0,1,0]
  | 7 => [1,0,0]
  | 8 => [0]
  | 9 => [1,0,1]
  | 10 => [0,1]
  | 11 => [1,0]
  | _ => []

private def sites : List Generator → Site → Site
  | [], i => i
  | k :: gs, i => pos k (sites gs i)

def unrotate (r : Fin 12) (s : State) : State := s ∘ sites (toZero r)
def changeMove (r : Fin 12) (m : Move) := (toZero r).foldl (fun n k => mv k n) m

theorem inverseRotation : ∀ r i,
    Fin.ofNat 60 (readSite (frameRow r.val) (sites (toZero r) i)) = i := by
  decide +kernel

private theorem rotateGoal (r : Fin 12) {s : State} (h : goal s) : goal (unrotate r s) := by
  obtain ⟨p,rfl⟩ := h
  refine ⟨(toZero r).foldl (fun n k => rot k n) p,funext ?_⟩
  exact (by decide +kernel : ∀ r p i, unrotate r (frame p) i =
    frame ((toZero r).foldl (fun n k => rot k n) p) i) r p

private theorem mapped (r : Fin 12) (s : State) (w : List Move) :
    unrotate r (run s w) = run (unrotate r s) (w.map (changeMove r)) := by
  have exchange (gs : List Generator) (m : Move) (i : Site) :
      src m (sites gs i) = sites gs (src (gs.foldl (fun n k => mv k n) m) i) := by
    induction gs generalizing m with
    | nil => rfl
    | cons k gs ih => rw [sites,commute,ih]; rfl
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    have eq : unrotate r (step s m) = step (unrotate r s) (changeMove r m) := by
      funext i
      exact congrArg s (exchange (toZero r) m i)
    change unrotate r (run (step s m) w) = _
    rw [ih,eq]
    rfl

def word (r : Fin 12) (a b : List Move) := (undo a ++ b).map (changeMove r)

theorem join {F : State → State} {x t : State} {a b : List Move} {r : Fin 12}
    (comm : ∀ s m, F (step s m) = step (F s) m)
    (start : unrotate r (F (frame r)) = t)
    (left : run x a = frame r) (right : goal (run (F x) b)) :
    goal (run t (word r a b)) := by
  have lift : ∀ w : List Move, ∀ s, F (run s w) = run (F s) w := by
    intro w
    induction w with
    | nil => exact fun _ => rfl
    | cons m w ih => exact fun s => (ih (step s m)).trans (congrArg (fun y => run y w) (comm s m))
  rw [← start,word,← mapped]
  apply rotateGoal
  rw [run_append,← lift,← (run_eq x _ a).mp left]
  exact right

theorem bound {F : State → State} {x t : State} {a b : List Move} {r : Fin 12}
    (comm : ∀ s m, F (step s m) = step (F s) m)
    (start : F solved = t) (frameLaw : unrotate r (F (frame r)) = F solved)
    (left : run x a = frame r) (right : goal (run (F x) b)) :
    within t (a.length + b.length) :=
  ⟨word r a b,by simp [word,undo_length],join comm (frameLaw.trans start) left right⟩

open SharedCases in
theorem frameStart (t : State) (r : Fin 12) :
    unrotate r (translate t (frame r)) = translate t solved := by
  have atSite (x : State) (i : Site) :
      translate t x i = t (Fin.ofNat 60 (translate Fin.val x i)) := by
    unfold translate
    split <;> simp
    apply congrArg t
    apply Fin.ext
    simp [Fin.ofNat]
  funext i
  change translate t (frame r) (sites (toZero r) i) = _
  rw [atSite,atSite solved]
  exact congrArg (fun j => t (Fin.ofNat 60 j)) ((by decide +kernel : ∀ r i,
    unrotate r (translate Fin.val (frame r)) i = translate Fin.val solved i) r i)

open SharedCases in
theorem within_join {x t : State} {a b : List Move} {r : Fin 12}
    (start : translate t solved = t)
    (left : run x a = frame r) (right : goal (run (translate t x) b)) :
    within t (a.length + b.length) :=
  bound (move t) start (frameStart t r) left right

end Fto.Lower.SampleJoin
