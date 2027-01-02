import Fto.Lower.HalfCases
import Fto.Lower.Neighbor

/-! Internal pruning for shortest extensions. A link changes frame
after its move. Its inverse renaming pulls the suffix back to the
input frame. The renaming may depend on the whole current row. -/
namespace Fto.Lower.HalfPrune
open HalfCases SharedCases SharedShell
variable {c : Pair} {x : State} {n : Nat} {v : Row c}

def Opp (a b : Move) := descending a b = true ∨ descending b a = true
instance (a b : Move) : Decidable (Opp a b) := by unfold Opp; infer_instance

structure Links (c : Pair) where
  next : State → Move → State
  back : State → Move → Move → Move
  legalNext : ∀ x m, legal x → legal (next x m)
  lift : ∀ x m w, legal x → HalfCases.key c (run (next x m) w) =
    HalfCases.key c (run (step x m) (w.map (back x m)))
  opposite : ∀ x m b d, legal x → Opp b d → Opp (back x m b) (back x m d)

/-- Read a streamed path back into the first frame. -/
def raw (L : Links c) (x : State) : List Move → List Move
  | [] => []
  | m :: w => m :: (raw L (L.next x m) w).map (L.back x m)

def finish (L : Links c) (x : State) : List Move → State
  | [] => x
  | m :: w => finish L (L.next x m) w

theorem liftPath (L : Links c) (hx : legal x) (w : List Move) :
    HalfCases.key c (finish L x w) = HalfCases.key c (run x (raw L x w)) ∧
    (raw L x w).length = w.length := by
  induction w generalizing x with
  | nil => exact ⟨rfl,rfl⟩
  | cons m w ih =>
    obtain ⟨e,l⟩ := ih (L.legalNext x m hx)
    exact ⟨e.trans (L.lift x m _ hx),by simp only [raw,List.length_cons,List.length_map,l]⟩

def Guard (L : Links c) (x : State) (a : Move) (w : List Move) :=
  (∀ b u, w = b :: u → allow a (L.back x a b) = true) ∧
  ∀ b d u, w = b :: d :: u → Opp a (L.back x a b) →
    ¬ Opp b (L.back (L.next x a) b d)

def Keep (L : Links c) (x : State) : List Move → Prop
  | [] => True
  | a :: w => Guard L x a w ∧ Keep L (L.next x a) w

private theorem edge (c : Pair) (hx : legal x) (m : Move) :
    Edge (HalfCases.key c) (HalfCases.key c x) (HalfCases.key c (step x m)) := ⟨x,hx,m,rfl,rfl⟩

private theorem walk (c : Pair) (hx : legal x) (w : List Move) :
    Walk (Edge (HalfCases.key c)) (HalfCases.key c x) w.length (HalfCases.key c (run x w)) := by
  induction w generalizing x with
  | nil => exact .nil
  | cons m w ih =>
    rw [List.length_cons,Nat.add_comm]
    exact Walk.join (.snoc .nil (edge c hx m)) (ih (legal_run hx [m]))

set_option maxHeartbeats 8000000 in
private theorem commute (x : State) {a b : Move} (h : Opp a b) :
    step (step x a) b = step (step x b) a := by
  have eq : ∀ a b, Opp a b → ∀ i, src a (src b i) = src b (src a i) := by decide +kernel
  exact funext fun i => congrArg x (eq a b h i)

private theorem distinct (hx : legal x)
    (h : Shell (Edge (HalfCases.key c)) (HalfCases.key c x) n v)
    (a b : Move) (w : List Move) (len : w.length + 2 = n)
    (e : HalfCases.key c (run (step (step x a) b) w) = v) : face a ≠ face b := by
  intro eq
  have cases' : ∀ a b, face a = face b → b = a ∨ b = inverse a := by decide +kernel
  rw [← e] at h
  rcases cases' a b eq with rfl|rfl
  · rw [double_step] at h
    exact h.2 (w.length+1) (by omega) (walk c hx (inverse b :: w))
  · rw [undo_step] at h
    exact h.2 _ (by omega : w.length < n) (walk c hx w)

private theorem guard (L : Links c) (hx : legal x)
    (h : Shell (Edge (HalfCases.key c)) (HalfCases.key c x) (n+1) v)
    (a : Move) (w : List Move)
    (least : ∀ b, Walk (Edge (HalfCases.key c)) (HalfCases.key c (step x b)) n v →
      face a ≤ face b)
    (len : (raw L x (a::w)).length = n+1)
    (e : HalfCases.key c (run x (raw L x (a::w))) = v) : Guard L x a w := by
  constructor
  · rintro b u rfl
    let m := L.back x a b
    let t := (raw L (L.next (L.next x a) b) u).map (L.back (L.next x a) b) |>.map (L.back x a)
    change (a :: m :: t).length = _ at len
    simp only [List.length_cons] at len
    change HalfCases.key c (run (step (step x a) m) t) = v at e
    have ne := distinct hx h a m t len e
    have ok : descending a m = false := by
      cases he : descending a m with
      | false => rfl
      | true =>
        rw [commute x (.inl he)] at e
        have w' := walk c (show legal (step x m) from legal_run hx [m]) (a :: t)
        rw [show (a::t).length = n by simp only [List.length_cons]; omega] at w'
        have le := least m (by rw [← e]; exact w')
        have lt := (by decide +kernel : ∀ a b, descending a b = true → face b < face a) a m he
        omega
    change allow a m = true
    simp [allow,ne,ok]
  · rintro b d u rfl ab bd
    let m := L.back x a b
    let k := L.back x a (L.back (L.next x a) b d)
    have mk : Opp m k := L.opposite x a _ _ hx bd
    have eq := (by decide +kernel : ∀ a b d, Opp a b → Opp b d → face a = face d) a m k ab mk
    let t := (raw L (L.next (L.next (L.next x a) b) d) u).map
      (L.back (L.next (L.next x a) b) d) |>.map (L.back (L.next x a) b) |>.map (L.back x a)
    change (a :: m :: k :: t).length = _ at len
    change HalfCases.key c (run (step (step (step x a) m) k) t) = v at e
    rw [commute (step x a) mk] at e
    exact distinct hx h a k (m :: t) len e eq

/-- Minimize only the next face among shortest continuations. Once the
new representative is chosen, repeat the argument in that new frame. -/
theorem complete (L : Links c) (hx : legal x)
    (h : Shell (Edge (HalfCases.key c)) (HalfCases.key c x) n v) :
    ∃ w : List Move, w.length = n ∧ Keep L x w ∧ HalfCases.key c (finish L x w) = v := by
  induction n generalizing x with
  | zero =>
    cases h.1
    exact ⟨[],rfl,trivial,rfl⟩
  | succ n ih =>
    let P := fun k => ∃ a, face a = k ∧
      Walk (Edge (HalfCases.key c)) (HalfCases.key c (step x a)) n v
    have someP : ∃ k, P k := by
      have p := h.1
      rw [Nat.add_comm] at p
      obtain ⟨u,w,q⟩ := p.cut
      have ed : Edge (HalfCases.key c) (HalfCases.key c x) u := by
        cases w with
        | snoc t e => cases t; exact e
      obtain ⟨m,rfl⟩ := (representative c hx u).mp ed
      exact ⟨_,m,rfl,q⟩
    obtain ⟨k,hk⟩ := someP
    obtain ⟨_,⟨a,rfl,p⟩,least⟩ := minimum (P := P) hk
    have tail : Shell (Edge (HalfCases.key c)) (HalfCases.key c (L.next x a)) n v := by
      have eq : HalfCases.key c (L.next x a) = HalfCases.key c (step x a) := L.lift x a [] hx
      rw [eq]
      refine ⟨p,?_⟩
      intro j lt w
      exact h.2 (1+j) (by omega) (Walk.join (.snoc .nil (edge c hx a)) w)
    obtain ⟨w,len,keep,e⟩ := ih (L.legalNext x a hx) tail
    have lift := liftPath L hx (a :: w)
    refine ⟨a :: w,by simp [len],⟨?_,keep⟩,e⟩
    exact guard L hx h a w (fun b t => least _ ⟨b,rfl,t⟩)
      (lift.2.trans (by simp [len])) (lift.1.symm.trans e)

def low (a : Move) := face a ∈ [0,1,2,4]

/-- Form used by the sampler. Compare the next face against the
transported first face, but order opposite turns in the original frame.
Transporting the inverse is harmless because only the face matters. -/
theorem boundary (a b old pulled : Move)
    (same : face old = face b ↔ face a = face pulled)
    (pair : Opp old b ↔ Opp a pulled) :
    allow a pulled = true ↔ face old ≠ face b ∧ (Opp old b → low a) := by
  rw [ne_eq,same,pair]
  exact (by unfold low; decide +kernel : ∀ a m, allow a m = true ↔
    ¬ face a = face m ∧ (Opp a m → low a)) a pulled

/-- The inward move p at x must actually reach a predecessor one
step farther from v. No unique predecessor or minimizer is required. -/
theorem inward (hx : legal x) (p : Move)
    (h : Shell (Edge (HalfCases.key c)) (HalfCases.key c (step x p)) (n+1) v)
    (a : Move) (w : List Move) (len : (a::w).length = n)
    (e : HalfCases.key c (run x (a::w)) = v) :
    face p ≠ face a ∧ ∀ b u, w = b::u → Opp a b → face p ≠ face b := by
  have hp : legal (step x p) := legal_run hx [p]
  have inv : face p = face (inverse p) :=
    (by decide +kernel : ∀ m, face m = face (inverse m)) p
  rw [inv]
  constructor
  · apply distinct hp h (inverse p) a w
    · simp only [List.length_cons] at len; omega
    · rw [undo_step]; exact e
  · rintro b u rfl ab
    apply distinct hp h (inverse p) b (a::u)
    · simp only [List.length_cons] at len ⊢; omega
    · rw [undo_step]
      change HalfCases.key c (run (step (step x b) a) u) = v
      rw [← commute x ab]
      exact e

end Fto.Lower.HalfPrune
