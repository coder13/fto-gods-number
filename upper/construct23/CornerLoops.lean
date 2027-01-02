import Fto.Model

/-! Short turns that preserve edges and cycle centers within a face.
They preserve the entire body whenever each face's three centers agree. -/
namespace Fto.Construct23.CornerLoops

def wordSrc : List Move → Site → Site
  | [], i => i
  | m :: w, i => src m (wordSrc w i)

theorem run_at (s : State) (w : List Move) (i : Site) :
    run s w i = s (wordSrc w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step s m) w i = _
    exact ih (step s m)

def loops (k : Fin 16) : List Move :=
  match k.val with
  | 0 => [0, 3, 0, 2, 8, 11, 0, 10, 0]
  | 1 => [0, 4, 0, 5, 8, 12, 0, 13, 0]
  | 2 => [0, 6, 0, 1, 8, 14, 0, 9, 0]
  | 3 => [1, 4, 1, 5, 9, 12, 1, 13, 1]
  | 4 => [3, 0, 3, 7, 11, 8, 3, 15, 3]
  | 5 => [3, 1, 3, 6, 11, 9, 3, 14, 3]
  | 6 => [3, 5, 3, 4, 11, 13, 3, 12, 3]
  | 7 => [4, 1, 4, 6, 12, 9, 4, 14, 4]
  | 8 => [8, 1, 8, 6, 0, 9, 8, 14, 8]
  | 9 => [8, 2, 8, 3, 0, 10, 8, 11, 8]
  | 10 => [8, 5, 8, 4, 0, 13, 8, 12, 8]
  | 11 => [9, 5, 9, 4, 1, 13, 9, 12, 9]
  | 12 => [11, 4, 11, 5, 3, 12, 11, 13, 11]
  | 13 => [11, 6, 11, 1, 3, 14, 11, 9, 11]
  | 14 => [11, 7, 11, 0, 3, 15, 11, 8, 11]
  | _ => [12, 6, 12, 1, 4, 14, 12, 9, 12]

/-- Each loop has exactly the corner action of a single face turn. -/
def cornerMove (k : Fin 16) : Move :=
  match k.val with
  | 0 => 6
  | 1 => 3
  | 2 => 4
  | 3 => 7
  | 4 => 5
  | 5 => 0
  | 6 => 1
  | 7 => 2
  | 8 => 12
  | 9 => 14
  | 10 => 11
  | 11 => 15
  | 12 => 9
  | 13 => 8
  | 14 => 13
  | _ => 10

theorem corner_site (k : Fin 16) (i : Site) (hi : i.val < 24) :
    wordSrc (loops k) i = src (cornerMove k) i := by
  have h : ∀ k i, i.val < 24 → wordSrc (loops k) i = src (cornerMove k) i := by
    decide +kernel
  exact h k i hi

theorem corner_action (s : State) (k : Fin 16) (i : Site) (hi : i.val < 24) :
    run s (loops k) i = step s (cornerMove k) i := by
  rw [run_at, corner_site k i hi]
  rfl

def BodyEq (s t : State) : Prop := ∀ i : Site, 24 ≤ i.val → s i = t i

def FaceMono (s : State) : Prop :=
  ∀ i j : Site, 36 ≤ i.val → i.val / 3 = j.val / 3 → s i = s j

theorem length_loop : ∀ k, (loops k).length = 9 := by decide +kernel

/-- Each source either stays fixed or remains in the same center triple. -/
theorem site_loop : ∀ k (i : Site), 24 ≤ i.val →
    wordSrc (loops k) i = i ∨
      (36 ≤ i.val ∧ (wordSrc (loops k) i).val / 3 = i.val / 3) := by
  decide +kernel

theorem preserve (s : State) (h : FaceMono s) (k : Fin 16) :
    BodyEq (run s (loops k)) s := by
  intro i hi
  rw [run_at]
  rcases site_loop k i hi with e | ⟨hc,he⟩
  · rw [e]
  · exact h _ _ (by have := he; omega) he

theorem mono_of_bodyEq {s t : State} (h : BodyEq s t) (ht : FaceMono t) :
    FaceMono s := by
  intro i j hi hij
  have hj : 24 ≤ j.val := by omega
  exact (h i (by omega)).trans ((ht i j hi hij).trans (h j hj).symm)

def loopFace (k : Fin 16) : Fin 8 :=
  match k.val with
  | 0 => 6
  | 1 => 3
  | 2 => 4
  | 3 => 7
  | 4 => 5
  | 5 => 0
  | 6 => 1
  | 7 => 2
  | 8 => 4
  | 9 => 6
  | 10 => 3
  | 11 => 7
  | 12 => 1
  | 13 => 0
  | 14 => 5
  | _ => 2

def LocalMono (s : State) (f : Fin 8) : Prop :=
  ∀ i j : Site, i.val / 3 = 12 + f.val → j.val / 3 = 12 + f.val → s i = s j

theorem site_local : ∀ k (i : Site), 24 ≤ i.val →
    wordSrc (loops k) i = i ∨
      (i.val / 3 = 12 + (loopFace k).val ∧
       (wordSrc (loops k) i).val / 3 = 12 + (loopFace k).val) := by
  decide +kernel

theorem preserve_local (s : State) (k : Fin 16) (h : LocalMono s (loopFace k)) :
    BodyEq (run s (loops k)) s := by
  intro i hi
  rw [run_at]
  rcases site_local k i hi with e | ⟨hi',hj⟩
  · rw [e]
  · exact h _ _ hj hi'

theorem local_of_bodyEq {s t : State} (h : BodyEq s t) (f : Fin 8)
    (ht : LocalMono t f) : LocalMono s f := by
  intro i j hi hj
  have ai : 24 ≤ i.val := by have := f.isLt; omega
  have aj : 24 ≤ j.val := by have := f.isLt; omega
  exact (h i ai).trans ((ht i j hi hj).trans (h j aj).symm)

def chain (ks : List (Fin 16)) : List Move := ks.flatMap loops

theorem preserve_chain (s : State) (h : FaceMono s) (ks : List (Fin 16)) :
    BodyEq (run s (chain ks)) s := by
  induction ks generalizing s with
  | nil => intro i hi; rfl
  | cons k ks ih =>
    have hb := preserve s h k
    have hm : FaceMono (run s (loops k)) := mono_of_bodyEq hb h
    have hr := ih _ hm
    change BodyEq (run s (loops k ++ chain ks)) s
    rw [run_append]
    exact fun i hi => (hr i hi).trans (hb i hi)

theorem preserve_chain_local (s : State) (ks : List (Fin 16))
    (h : ∀ k ∈ ks, LocalMono s (loopFace k)) :
    BodyEq (run s (chain ks)) s := by
  induction ks generalizing s with
  | nil => intro i hi; rfl
  | cons k ks ih =>
    have hb := preserve_local s k (h k (by simp))
    have ht : ∀ j ∈ ks, LocalMono (run s (loops k)) (loopFace j) := by
      intro j hj
      exact local_of_bodyEq hb _ (h j (by simp [hj]))
    have hr := ih _ ht
    change BodyEq (run s (loops k ++ chain ks)) s
    rw [run_append]
    exact fun i hi => (hr i hi).trans (hb i hi)

def loopForMove (m : Move) : Fin 16 :=
  match m.val with
  | 0 => 5
  | 1 => 6
  | 2 => 7
  | 3 => 1
  | 4 => 2
  | 5 => 4
  | 6 => 0
  | 7 => 3
  | 8 => 13
  | 9 => 12
  | 10 => 15
  | 11 => 10
  | 12 => 8
  | 13 => 14
  | 14 => 9
  | _ => 11

theorem loopForMove_spec : ∀ m, cornerMove (loopForMove m) = m := by
  decide +kernel

def CornerEq (s t : State) : Prop := ∀ i : Site, i.val < 24 → s i = t i

theorem corner_src : ∀ m (i : Site), i.val < 24 → (src m i).val < 24 := by
  decide +kernel

theorem run_corner_eq {s t : State} (h : CornerEq s t) (w : List Move) :
    CornerEq (run s w) (run t w) := by
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih =>
    have ht : CornerEq (step s m) (step t m) := fun i hi => h _ (corner_src m i hi)
    exact ih ht

def simulate (w : List Move) : List Move := chain (w.map loopForMove)

theorem simulate_length (w : List Move) : (simulate w).length = w.length * 9 := by
  induction w with
  | nil => rfl
  | cons m w ih =>
    change (loops (loopForMove m) ++ simulate w).length = _
    rw [List.length_append, length_loop, ih, List.length_cons, Nat.succ_mul]
    omega

theorem simulate_corner (s : State) (w : List Move) :
    CornerEq (run s (simulate w)) (run s w) := by
  induction w generalizing s with
  | nil => intro i hi; rfl
  | cons m w ih =>
    have h : CornerEq (run s (loops (loopForMove m))) (step s m) := by
      intro i hi
      rw [corner_action s _ i hi, loopForMove_spec]
    have ht := run_corner_eq h (simulate w)
    have hr := ih (step s m)
    change CornerEq (run s (loops (loopForMove m) ++ simulate w)) (run (step s m) w)
    rw [run_append]
    exact fun i hi => (ht i hi).trans (hr i hi)

theorem simulate_body (s : State) (w : List Move)
    (h : ∀ m ∈ w, LocalMono s (loopFace (loopForMove m))) :
    BodyEq (run s (simulate w)) s := by
  apply preserve_chain_local
  intro k hk
  obtain ⟨m, hm, rfl⟩ := List.mem_map.mp hk
  exact h m hm

#print axioms simulate_corner
#print axioms simulate_body
#print axioms corner_action
#print axioms preserve_chain
#print axioms preserve_chain_local
end Fto.Construct23.CornerLoops
