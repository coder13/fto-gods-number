import Fto.Lower.SharedShell
import Fto.Lower.TwistBall

/-! Concrete rows from lower/h200/six_supergroup.py, in native site order.
The translation is the relabeling of *pieces* in six_lifts.py. A single
corner colour does not determine a piece. Two cyclically consecutive
colours identify an oriented solved corner site. -/
namespace Fto.Lower.SharedCases

set_option maxHeartbeats 60000000
set_option maxRecDepth 16000

def case31 : State := readSite 0x2727272828282424242b2b2b2a2a2a2525252929292626261e1a1f1b23211d1c22201918070206050401030000060204050301070600030504020701
def case32 : State := readSite 0x2727272828282424242b2b2b2a2a2a2525252929292626261e1a1f1b23211d1c22201918060507020300040102040006010705030305060007010402

def target (alt : Bool) : State := if alt then case32 else case31

theorem alternate : Twist.flip case31 = case32 :=
  funext (by decide +kernel : ∀ i, Twist.flip case31 i = case32 i)

theorem sameBody : body case31 = body case32 :=
  funext (by decide +kernel : ∀ i, body case31 i = body case32 i)

private def around (i : Site) : Site := Fin.ofNat 60 (4*(i.val/4) + (i.val+1)%4)

private def pose (a b : Nat) : Site :=
  Fin.ofNat 60 ((0x1300000a070000000e0000110003061000000f0000000000000000010817000005000000150c1202000b000000000900001604000000000d000014000000
    >>> (8*(8*a+b))) % 256)

theorem decodeCorner : ∀ i : Site, i.val < 24 →
    pose (solved i) (solved (around i)) = i := by decide +kernel

/-- Pick the first site of a solved centre triple. All three labels
agree on the monochromatic targets considered here. -/
def translate (t x : State) (i : Site) :=
  if i.val < 24 then t (pose (x i) (x (around i)))
  else t (Fin.ofNat 60 (if x i < 36 then x i else 36 + 3*(x i - 36)))

theorem move (t x : State) (m : Move) :
    translate t (step x m) = step (translate t x) m := by
  have h : ∀ m i, ((src m i).val < 24 ↔ i.val < 24) ∧
      (i.val < 24 → src m (around i) = around (src m i)) := by decide +kernel
  funext i
  unfold step translate
  by_cases hi : i.val < 24
  · simp only [(h m i).1,hi,ite_true,(h m i).2 hi]
  · simp only [(h m i).1,hi,ite_false]

theorem path (t x : State) (w : List Move) :
    translate t (run x w) = run (translate t x) w := by
  induction w generalizing x with
  | nil => rfl
  | cons m w ih =>
    change translate t (run (step x m) w) = _
    rw [ih,move]
    rfl

theorem start (a : Bool) : translate (target a) solved = target a :=
  funext ((by decide +kernel : ∀ a i, translate (target a) solved i = target a i) a)

theorem alternateAt {x : State} (hx : legal x) :
    translate case32 x = Twist.flip (translate case31 x) := by
  obtain ⟨w,rfl⟩ := hx
  rw [path,path,Twist.flip_run,show translate case31 solved = case31 from start false,
    show translate case32 solved = case32 from start true,alternate]

/-- Both raw translations square to this same nonidentity action. -/
def square : State := translate case31 case31

theorem squareAt (a : Bool) {x : State} (hx : legal x) :
    translate (target a) (translate (target a) x) = translate square x := by
  obtain ⟨w,rfl⟩ := hx
  rw [path,start,path,path]
  have eq : ∀ a i, translate (target a) (target a) i = translate square solved i :=
    by decide +kernel
  rw [funext (eq a)]

theorem square_ne : square ≠ solved := by
  intro h
  exact (by decide +kernel : square 0 ≠ solved 0) (congrFun h 0)

theorem squareTwice {x : State} (hx : legal x) :
    translate square (translate square x) = x := by
  obtain ⟨w,rfl⟩ := hx
  rw [path,path,funext (by decide +kernel : ∀ i,
    translate square (translate square solved) i = solved i)]

/-- Native moves from lower/h200/results/six-pair-22.tsv. -/
def solution : Bool → List Move
  | false => [10,0,4,9,11,0,14,12,3,14,2,8,1,7,3,13,3,7,13,10,4,3]
  | true => [4,9,10,1,10,9,13,14,12,5,2,8,11,5,14,7,5,8,2,7,4,8]

def finish (a : Bool) : Fin 12 := if a then 4 else 0

theorem replay (a : Bool) :
    run (target a) (solution a) = Orbit.frame (finish a) :=
  funext ((by decide +kernel : ∀ a i,
    run (target a) (solution a) i = Orbit.frame (finish a) i) a)

theorem solved22 (a : Bool) : within (target a) 22 :=
  ⟨solution a, (by decide +kernel : ∀ b, (solution b).length ≤ 22) a, finish a, replay a⟩

theorem within31 : within case31 22 := solved22 false
theorem within32 : within case32 22 := solved22 true

/-- The frame conversion is only for legality. Undoing the first word
from the twisted solved state and applying the second reaches frame 4.
This avoids importing a long general-purpose frame witness. -/
private theorem frameLegal (a : Bool) : legal (Orbit.frame (finish a)) := by
  cases a with
  | false => exact ⟨[],funext (by decide +kernel : ∀ i, solved i = Orbit.frame 0 i)⟩
  | true =>
    let w := undo (solution false) ++ solution true
    have h : run Twist.target w = Orbit.frame 4 :=
      funext (by decide +kernel : ∀ i, run Twist.target w i = Orbit.frame 4 i)
    exact h ▸ legal_run Twist.reachable w

theorem reverseReplay (a : Bool) :
    run (Orbit.frame (finish a)) (undo (solution a)) = target a :=
  ((run_eq _ _ _).mp (replay a)).symm

theorem reachable (a : Bool) : legal (target a) := by
  rw [← reverseReplay a]
  exact legal_run (frameLegal a) _

theorem legal31 : legal case31 := reachable false
theorem legal32 : legal case32 := reachable true

theorem preserves (a : Bool) {x : State} (hx : legal x) :
    legal (translate (target a) x) := by
  obtain ⟨w,rfl⟩ := hx
  rw [path,start]
  exact legal_run (reachable a) _

theorem fourth (a : Bool) {x : State} (hx : legal x) :
    let f := translate (target a)
    f (f (f (f x))) = x := by
  dsimp only
  rw [squareAt a (preserves a (preserves a hx)),squareAt a hx,squareTwice hx]

/-- An inverse can use the same move-equivariant relabeling three times. -/
def back (a : Bool) (x : State) :=
  let f := translate (target a)
  f (f (f x))

theorem inverseAt (a : Bool) {x : State} (hx : legal x) :
    back a (translate (target a) x) = x ∧ translate (target a) (back a x) = x :=
  ⟨fourth a hx,fourth a hx⟩

theorem back_move (a : Bool) (x : State) (m : Move) :
    back a (step x m) = step (back a x) m := by
  simp only [back,move]

/-- A common square-invariance check suffices for both quotient
involutions. Descent of each translation still needs to be proved. -/
theorem quotientTwice {Q : Type} (key : State → Q) (T : Bool → Q → Q)
    (descend : ∀ a x, legal x → T a (key x) = key (translate (target a) x))
    (collapse : ∀ x, legal x → key (translate square x) = key x)
    (a : Bool) {x : State} (hx : legal x) : T a (T a (key x)) = key x := by
  rw [descend a x hx,descend a _ (preserves a hx),squareAt a hx,collapse _ hx]

/-- Edges generated by real turns. Use the image of legal states as Q
to discharge the surjectivity condition below. -/
def Edge {Q : Type} (key : State → Q) (x y : Q) :=
  ∃ s, legal s ∧ ∃ m, key s = x ∧ key (step s m) = y

private theorem legalStep {s : State} (hs : legal s) (m : Move) : legal (step s m) :=
  legal_run hs [m]

theorem mirror {Q : Type} (key : State → Q) (T : Bool → Q → Q)
    (onto : ∀ y, ∃ x, legal x ∧ key x = y)
    (descend : ∀ a x, legal x → T a (key x) = key (translate (target a) x))
    (collapse : ∀ x, legal x → key (translate square x) = key x)
    (a : Bool) : SharedShell.Mirror (Edge key) (T a) where
  sym := by
    rintro _ _ ⟨s,h,m,rfl,rfl⟩
    exact ⟨step s m,legalStep h m,inverse m,rfl,congrArg key (undo_step s m)⟩
  twice := by
    intro y
    obtain ⟨x,h,rfl⟩ := onto y
    exact quotientTwice key T descend collapse a h
  map := by
    rintro _ _ ⟨s,h,m,rfl,rfl⟩
    refine ⟨_,preserves a h,m,(descend a s h).symm,?_⟩
    rw [descend a _ (legalStep h m),move]

theorem targetKey {Q : Type} (key : State → Q) (T : Bool → Q → Q)
    (descend : ∀ a x, legal x → T a (key x) = key (translate (target a) x))
    (a : Bool) : key (target a) = T a (key solved) := by
  rw [descend a solved ⟨[],rfl⟩,start]

theorem turn {Q : Type} (key : State → Q) (a : Bool) (w : List Move) (m : Move) :
    Edge key (key (run (target a) w)) (key (step (run (target a) w) m)) :=
  ⟨_,legal_run (reachable a) w,m,rfl,rfl⟩

end Fto.Lower.SharedCases
