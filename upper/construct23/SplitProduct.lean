import ArrivalUnion

/-! Costed split certificates. A terminal word preserving a site partition
    acts independently on the two projections. A caller may look up a head
    and tail using compact keys, but must match BOTH projections for the same
    ordered pair and charge the actual concatenated word. -/
namespace Fto.Construct23.SplitProduct
open Fto Fto.Construct23.ArrivalUnion

def project (p : Site → Bool) (s : State) : State :=
  fun i => if p i then s i else 0

def stable (p : Site → Bool) (m : Move) : Prop :=
  ∀ i, p (src m i) = p i

theorem project_step (p : Site → Bool) (m : Move) (h : stable p m) (s : State) :
    project p (step s m) = step (project p s) m := by
  funext i
  simp only [project, step]
  rw [h i]

theorem project_run (p : Site → Bool) (w : List Move)
    (h : ∀ m ∈ w, stable p m) (s : State) :
    project p (run s w) = run (project p s) w := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change project p (run (step s m) w) = run (step (project p s) m) w
    rw [ih (fun k hk => h k (List.mem_cons_of_mem _ hk)), project_step p m (h m (by simp))]

theorem stable_other {p : Site → Bool} {m : Move} (h : stable p m) :
    stable (fun i => !(p i)) m := fun i => congrArg Bool.not (h i)

theorem project_ext (p : Site → Bool) {s t : State}
    (l : project p s = project p t)
    (r : project (fun i => !(p i)) s = project (fun i => !(p i)) t) : s = t := by
  funext i
  have a := congrFun l i
  have b := congrFun r i
  cases h : p i <;> simp [project, h] at a b
  · exact b
  · exact a

/-- The same head and tail must witness both halves. The head may start at
    any goal frame. Only the tail needs to preserve the partition. -/
theorem covered {I J : Type} (p : Site → Bool) (start : I → State)
    (headWord : I → List Move) (tailWord : J → List Move)
    (goalStart : ∀ i, goal (start i))
    (tailStable : ∀ j m, m ∈ tailWord j → stable p m)
    {s : State} {n : Nat} (i : I) (j : J)
    (cost : (headWord i).length + (tailWord j).length ≤ n)
    (left : project p s = run (project p (run (start i) (headWord i))) (tailWord j))
    (right : project (fun x => !(p x)) s =
      run (project (fun x => !(p x)) (run (start i) (headWord i))) (tailWord j)) :
    within s n := by
  have l := project_run p (tailWord j) (tailStable j) (run (start i) (headWord i))
  have r := project_run (fun x => !(p x)) (tailWord j)
    (fun m hm => stable_other (tailStable j m hm)) (run (start i) (headWord i))
  have eq : run (start i) (headWord i ++ tailWord j) = s := by
    rw [run_append]
    apply project_ext p
    · exact l.trans left.symm
    · exact r.trans right.symm
  refine ⟨back (headWord i ++ tailWord j), ?_, ?_⟩
  · simpa only [back_length, List.length_append] using cost
  · rw [← eq, undo]
    exact goalStart i

/-- A region certificate can use a target-dependent lookup. Its two
    projection checks may be proved by separate small tables. -/
theorem region {I J : Type} (p : Site → Bool) (start : I → State)
    (headWord : I → List Move) (tailWord : J → List Move)
    (goalStart : ∀ i, goal (start i))
    (tailStable : ∀ j m, m ∈ tailWord j → stable p m)
    (R : State → Prop) (headFor : State → I) (tailFor : State → J)
    (cost : ∀ s, R s → (headWord (headFor s)).length + (tailWord (tailFor s)).length ≤ 23)
    (left : ∀ s, R s → project p s =
      run (project p (run (start (headFor s)) (headWord (headFor s)))) (tailWord (tailFor s)))
    (right : ∀ s, R s → project (fun x => !(p x)) s =
      run (project (fun x => !(p x)) (run (start (headFor s)) (headWord (headFor s)))) (tailWord (tailFor s))) :
    ∀ s, R s → within s 23 :=
  fun s hs => covered p start headWord tailWord goalStart tailStable
    (headFor s) (tailFor s) (cost s hs) (left s hs) (right s hs)

/-- Pi182's active corner/centre sites form one part. The other part
    consists of the edges and inactive centres. -/
def activeCore (i : Site) : Bool :=
  i.val < 24 || (36 ≤ i.val && i.val < 45) || (51 ≤ i.val && i.val < 54)

def hMove (m : Move) : Prop := m.val ∈ ([3,4,6,7,11,12,14,15] : List Nat)

instance (m : Move) : Decidable (hMove m) := by unfold hMove; infer_instance

theorem h_stable (m : Move) (hm : hMove m) : stable activeCore m := by
  have check : ∀ m : Move, hMove m → ∀ i : Site, activeCore (src m i) = activeCore i := by
    decide +kernel
  exact check m hm

/-- A small physical control using Pi182's first prefix and an H turn.
    This tests the product rule, not the 933,120-state native census. -/
def controlStart : State := fun i => solved (Fin.ofNat 60 (readSite (frameRow 6) i))
def controlHead : List Move := [3,7,2,15,9,6,5,15,2,12,7,3,8,6,3,15,13]
def controlTail : List Move := [3]

theorem control {s : State}
    (l : project activeCore s = run (project activeCore (run controlStart controlHead)) controlTail)
    (r : project (fun i => !(activeCore i)) s =
      run (project (fun i => !(activeCore i)) (run controlStart controlHead)) controlTail) :
    within s 23 := by
  apply covered activeCore (fun _ : Unit => controlStart) (fun _ => controlHead)
    (fun _ : Unit => controlTail) (fun _ => ⟨6, rfl⟩) _ () () _ l r
  · intro _ m hm
    apply h_stable m
    have e : m = 3 := by simpa [controlTail] using hm
    subst m
    decide
  · decide

theorem control_replay : within (run (run controlStart controlHead) controlTail) 23 :=
  control (project_run activeCore controlTail
    (fun m hm => by
      apply h_stable
      have e : m = 3 := by simpa [controlTail] using hm
      subst m
      decide) _) 
    (project_run (fun i => !(activeCore i)) controlTail
      (fun m hm => stable_other (h_stable m (by
        have e : m = 3 := by simpa [controlTail] using hm
        subst m
        decide))) _)

#print axioms covered
#print axioms region
#print axioms h_stable
#print axioms control_replay
end Fto.Construct23.SplitProduct
