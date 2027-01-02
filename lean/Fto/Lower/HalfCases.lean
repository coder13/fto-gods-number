import Fto.Lower.HalfStarts
import Fto.Lower.SharedOdd

/-! Reduced symmetries for the three pairs in six_half.py. Each pair
uses a common quotient defined by generators. No counts of orbits,
group elements or canonical rows are needed. -/
namespace Fto.Lower.HalfCases
open Orbit SharedCases
set_option maxHeartbeats 60000000
set_option maxRecDepth 8192

variable (c : Pair)

def F (a : Bool) := translate (seed c a)

theorem start (a : Bool) : F c a solved = seed c a := by
  cases c <;> exact funext (by revert a; decide +kernel)

theorem preserves (a : Bool) {x : State} (hx : legal x) : legal (F c a x) := by
  obtain ⟨w,rfl⟩ := hx
  rw [F,path,show translate (seed c a) solved = seed c a from start c a]
  exact legal_run (reachable c a) _

/-- The first two relabelings generate all the frames. The third
is their common square for the first two pairs. For the third pair
the square is trivial, so conjugate the first frame instead. -/
def root : Fin 3 → State
  | 0 => frame 1
  | 1 => frame 4
  | _ => if c = .third then F c false (translate (frame 1) (seed c false))
         else F c false (seed c false)

def H (j : Fin 3) := translate (root c j)

private theorem hstart (j : Fin 3) : H c j solved = root c j := by
  cases c <;> exact funext (by revert j; decide +kernel)

private theorem hlegal (j : Fin 3) {x : State} (hx : legal x) : legal (H c j x) := by
  obtain ⟨w,rfl⟩ := hx
  rw [H,path,show translate (root c j) solved = root c j from hstart c j]
  apply legal_run
  have hj : j = 0 ∨ j = 1 ∨ j = 2 :=
    (by decide +kernel : ∀ j : Fin 3, j = 0 ∨ j = 1 ∨ j = 2) j
  rcases hj with rfl|rfl|rfl
  · exact Physical.Frames.reachable 1
  · exact Physical.Frames.reachable 4
  · change legal (if c = .third then F c false (translate (frame 1) (seed c false))
          else F c false (seed c false))
    split
    · apply preserves c false
      obtain ⟨w,e⟩ := reachable c false
      rw [← e,path,show translate (frame 1) solved = frame 1 from
        funext (by decide +kernel : ∀ i, translate (frame 1) solved i = frame 1 i)]
      exact legal_run (Physical.Frames.reachable 1) _
    · exact preserves c false (reachable c false)

def Kword (j : Bool) : List Generator :=
  if c = .third then (if j then [5,4] else [2,2])
  else (if j then [3,5] else [2,5])
def K (j : Bool) := transform (Kword c j)

private theorem fixed (j : Bool) : K c j solved = solved := by
  cases c <;> exact funext (by revert j; decide +kernel)

private theorem mapped (gs : List Generator) (x : State) (w : List Move) :
    transform gs (run x w) = run (transform gs x) (w.map (turn gs)) := by
  induction gs generalizing x w with
  | nil => rw [show turn [] = id from rfl,List.map_id]; rfl
  | cons k gs ih =>
    change transform gs (act k (run x w)) = _
    rw [Orbit.equiv,ih,List.map_map]
    rfl

private theorem klegal (j : Bool) {x : State} (hx : legal x) : legal (K c j x) := by
  obtain ⟨w,rfl⟩ := hx
  rw [K,mapped,show transform (Kword c j) solved = solved from fixed c j]
  exact ⟨_,rfl⟩

def chain (js : List (Fin 3)) (x : State) := js.foldl (fun y j => H c j y) x

private theorem follow (js : List (Fin 3)) (x : State) (w : List Move) :
    chain c js (run x w) = run (chain c js x) w := by
  induction js generalizing x with
  | nil => rfl
  | cons j js ih =>
    change chain c js (translate (root c j) (run x w)) = _
    rw [path,ih]
    rfl

-- Conjugating each generator through F requires only a short correction
-- in H. Verify the correction at solved and commute through any path.
private def hfix : Fin 3 → List (Fin 3)
  | 0 => if c = .third then [2] else [0,2]
  | 1 => if c = .third then [1,1] else [1,1,2]
  | _ => if c = .third then [0] else [2]

private def kfix (j : Bool) : List (Fin 3) :=
  if c = .third then (if j then [0,2] else [1])
  else (if j then [2] else [1,1])

theorem throughH (a : Bool) (j : Fin 3) {x : State} (hx : legal x) :
    F c a (H c j x) = chain c (hfix c j) (F c a x) := by
  have base : ∀ a j i, F c a (H c j solved) i = chain c (hfix c j) (F c a solved) i :=
    by cases c <;> decide +kernel
  obtain ⟨w,rfl⟩ := hx
  unfold H F
  rw [path,path,path,follow]
  exact congrArg (fun s => run s w) (funext (base a j))

theorem throughK (a j : Bool) {x : State} (hx : legal x) :
    F c a (K c j x) = chain c (kfix c j) (K c j (F c a x)) := by
  have base : ∀ a j i, F c a (K c j solved) i = chain c (kfix c j) (K c j (F c a solved)) i :=
    by cases c <;> decide +kernel
  obtain ⟨w,rfl⟩ := hx
  unfold K F
  rw [mapped,path,path,mapped,follow]
  exact congrArg (fun s => run s (w.map (turn (Kword c j)))) (funext (base a j))

def squarePath : List (Fin 3) := if c = .third then [] else [2]

theorem square (a : Bool) {x : State} (hx : legal x) : F c a (F c a x) = chain c (squarePath c) x := by
  have base : ∀ a i, F c a (F c a solved) i = chain c (squarePath c) solved i := by cases c <;> decide +kernel
  obtain ⟨w,rfl⟩ := hx
  unfold F
  rw [path,path,follow]
  exact congrArg (fun s => run s w) (funext (base a))

abbrev Vertex := {x : State // legal x}

inductive Link (c : Pair) : Vertex → Vertex → Prop
  | h (x : Vertex) (j : Fin 3) : Link c x ⟨H c j x.val,hlegal c j x.property⟩
  | k (x : Vertex) (j : Bool) : Link c x ⟨K c j x.val,klegal c j x.property⟩

abbrev Row := Quot (Link c)

noncomputable def key (x : State) : Row c := by
  classical
  exact if hx : legal x then Quot.mk (Link c) ⟨x,hx⟩ else Quot.mk (Link c) ⟨solved,⟨[],rfl⟩⟩

private theorem key_of {x : State} (hx : legal x) :
    key c x = Quot.mk (Link c) ⟨x,hx⟩ := by simp [key,hx]

theorem keyH (j : Fin 3) {x : State} (hx : legal x) : key c (H c j x) = key c x := by
  rw [key_of c (hlegal c j hx),key_of c hx]
  exact (Quot.sound (Link.h (c := c) ⟨x,hx⟩ j)).symm

theorem keyK (j : Bool) {x : State} (hx : legal x) : key c (K c j x) = key c x := by
  rw [key_of c (klegal c j hx),key_of c hx]
  exact (Quot.sound (Link.k (c := c) ⟨x,hx⟩ j)).symm

theorem keyChain (js : List (Fin 3)) {x : State} (hx : legal x) :
    key c (chain c js x) = key c x := by
  induction js generalizing x with
  | nil => rfl
  | cons j js ih => exact (ih (hlegal c j hx)).trans (keyH c j hx)

noncomputable def T (a : Bool) : Row c → Row c :=
  Quot.lift (fun x : Vertex => key c (F c a x.val)) (by
    intro x y h
    cases h with
    | h j =>
      exact ((congrArg (key c) (throughH c a j x.property)).trans
        (keyChain c _ (preserves c a x.property))).symm
    | k j =>
      exact ((congrArg (key c) (throughK c a j x.property)).trans
        ((keyChain c _ (klegal c j (preserves c a x.property))).trans
          (keyK c j (preserves c a x.property)))).symm)

theorem descend (a : Bool) {x : State} (hx : legal x) :
    T c a (key c x) = key c (F c a x) := by
  rw [key_of c hx]
  rfl

private def framePath : Fin 12 → List (Fin 3)
  | 1 => [0]
  | 2 => [1,0,1,1]
  | 3 => [1,1,0,1]
  | 4 => [1]
  | 5 => [0,1]
  | 6 => [1,0]
  | 7 => [0,1,0]
  | 8 => [1,1]
  | 9 => [0,1,1]
  | 10 => [1,0,1]
  | 11 => [1,1,0]
  | _ => []

/-- No K action at all is needed to reach the twelve solved frames.
This also works for a computed key if its invariance is proved. -/
theorem allFrames {A : Type} (f : State → A)
    (stable : ∀ j : Fin 3, j.val < 2 → ∀ x, legal x → f (H c j x) = f x)
    (s : State) (hs : goal s) : f s = f solved := by
  obtain ⟨r,rfl⟩ := hs
  have check : ∀ r i, chain c (framePath r) solved i = frame r i := by cases c <;> decide +kernel
  change f (frame r) = _
  rw [← funext (check r)]
  have pure : ∀ r, ∀ j ∈ framePath r, j.val < 2 := by decide +kernel
  suffices ∀ js : List (Fin 3), (∀ j ∈ js, j.val < 2) → ∀ x, legal x → f (chain c js x) = f x from
    this _ (pure r) _ ⟨[],rfl⟩
  intro js
  induction js with
  | nil => exact fun _ _ _ => rfl
  | cons j js ih =>
    intro hp x h
    exact (ih (fun k hk => hp k (List.mem_cons_of_mem _ hk)) _ (hlegal c j h)).trans
      (stable j (hp j (by simp)) x h)

theorem finish (s : State) (hs : goal s) : key c s = key c solved :=
  allFrames c (key c) (fun j _ _ => keyH c j) s hs

theorem onto (y : Row c) : ∃ x, legal x ∧ key c x = y := by
  refine Quot.inductionOn y ?_
  exact fun x => ⟨x.val,x.property,key_of c x.property⟩

theorem mirror (a : Bool) : SharedShell.Mirror (Edge (key c)) (T c a) where
  sym := by
    rintro _ _ ⟨s,h,m,rfl,rfl⟩
    exact ⟨step s m,legal_run h [m],inverse m,rfl,congrArg (key c) (undo_step s m)⟩
  twice := by
    intro y
    obtain ⟨x,h,rfl⟩ := onto c y
    rw [descend c a h,descend c a (preserves c a h),square c a h,keyChain c _ h]
  map := by
    rintro _ _ ⟨s,h,m,rfl,rfl⟩
    refine ⟨_,preserves c a h,m,(descend c a h).symm,?_⟩
    rw [descend c a (show legal (step s m) from legal_run h [m])]
    exact (move _ _ _).symm |> congrArg (key c)

theorem targetKey (a : Bool) : key c (seed c a) = T c a (key c solved) := by
  rw [descend c a (x := solved) ⟨[],rfl⟩,start c]

theorem turnEdge (a : Bool) (w : List Move) (m : Move) :
    Edge (key c) (key c (run (seed c a) w)) (key c (step (run (seed c a) w) m)) :=
  ⟨_,legal_run (reachable c a) w,m,rfl,rfl⟩

private def outgoing (x : Vertex) (v : Row c) :=
  ∃ m, key c (step x.val m) = v

private theorem outgoingLink {x y : Vertex} (h : Link c x y) :
    outgoing c x = outgoing c y := by
  funext v
  apply propext
  cases h with
  | h j =>
    have he (m : Move) : key c (step (H c j x.val) m) = key c (step x.val m) := by
      rw [H,← move]
      exact keyH c j (legal_run x.property [m])
    exact exists_congr fun m => iff_of_eq (congrArg (· = v) (he m).symm)
  | k j =>
    have he (m : Move) :
        key c (step (K c j x.val) (turn (Kword c j) m)) = key c (step x.val m) := by
      have e : K c j (step x.val m) = step (K c j x.val) (turn (Kword c j) m) :=
        mapped (Kword c j) x.val [m]
      rw [← e]
      exact keyK c j (legal_run x.property [m])
    have ontoMove : ∀ j m, ∃ n, turn (Kword c j) n = m := by cases c <;> decide +kernel
    constructor
    · rintro ⟨m,e⟩
      exact ⟨_,(he m).trans e⟩
    · rintro ⟨m,e⟩
      obtain ⟨n,rfl⟩ := ontoMove j m
      exact ⟨n,(he n).symm.trans e⟩

/-- One legal representative per quotient row suffices. Expand all
sixteen moves from that representative. Arbitrary tie choices are safe
provided they belong to the same quotient row. -/
theorem representative {x : State} (hx : legal x) (v : Row c) :
    Edge (key c) (key c x) v ↔ ∃ m, key c (step x m) = v := by
  constructor
  · rintro ⟨s,h,m,e,rfl⟩
    rw [key_of c hx,key_of c h] at e
    have same : outgoing c ⟨s,h⟩ = outgoing c ⟨x,hx⟩ :=
      congrArg (Quot.lift (outgoing c) (fun _ _ => outgoingLink c)) e
    change outgoing c ⟨x,hx⟩ _
    rw [← same]
    exact ⟨m,rfl⟩
  · rintro ⟨m,rfl⟩
    exact ⟨x,hx,m,rfl,rfl⟩

/-- The second target can be probed by twisting the first translated
representative, then taking its quotient row. -/
theorem alternateKey {x : State} (hx : legal x) :
    T c true (key c x) = key c (Twist.flip (F c false x)) := by
  rw [descend c true hx]
  obtain ⟨w,rfl⟩ := hx
  unfold F
  rw [path,path,Twist.flip_run,show translate (seed c false) solved = _ from start c false,
      show translate (seed c true) solved = _ from start c true,alternate]

open SharedShell in
/-- Remaining obligations for exclusion are the three complete
no-hit checks. Sampled misses do not discharge these hypotheses. -/
theorem criterion (a : Bool) (rank : Row c → Nat)
    (pass : ∀ i, i ≤ 9 → ∀ j, j ≤ 1 →
      ¬ Hit (Edge (key c)) (T c a) rank (Shell (Edge (key c)) (key c solved) i) j)
    (extra : ¬ Hit (Edge (key c)) (T c a) rank
      (TwoNext (Edge (key c)) (Shell (Edge (key c)) (key c solved) 9)) 0)
    (odd : ¬ Hit (Edge (key c)) (T c a) rank
      (Next (Edge (key c)) (Next (Edge (key c)) (Shell (Edge (key c)) (key c solved) 9))) 1) :
    ¬ within (seed c a) 23 ∧ ¬ upper 23 := by
  have no := SharedShell.exclude23 (mirror c a) rank pass extra odd (key c) (seed c a)
    (targetKey c a) (finish c) (turnEdge c a)
  exact ⟨no,fun up => no (up _ (reachable c a))⟩

end Fto.Lower.HalfCases
