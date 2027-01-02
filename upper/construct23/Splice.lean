import Fto.Model

namespace Fto.Construct23

theorem undoPair (s : State) (a b : Move) :
    run (run s [inverse b, inverse a]) [a,b] = s := by
  change step (step (step (step s (inverse b)) (inverse a)) a) b = s
  have ha := undo_step (step s (inverse b)) (inverse a)
  have hb := undo_step s (inverse b)
  have ia : inverse (inverse a) = a := by
    apply Fin.ext
    change ((a.val + 8) % 16 + 8) % 16 = a.val
    omega
  have ib : inverse (inverse b) = b := by
    apply Fin.ext
    change ((b.val + 8) % 16 + 8) % 16 = b.val
    omega
  rw [ia] at ha
  rw [ib] at hb
  rw [ha, hb]

/-- A shorter spelling of the two incoming turns and an initial segment
of a known solution certifies the entire two-turn neighbor. -/
theorem splice (s : State) (a b : Move) (u v tail : List Move)
    (eq : ∀ x : State, run x ([a,b] ++ u) = run x v)
    (len : v.length + tail.length ≤ 23)
    (done : goal (run s (u ++ tail))) :
    within (run s [inverse b, inverse a]) 23 := by
  refine ⟨v ++ tail, by simpa using len, ?_⟩
  have e := eq (run s [inverse b, inverse a])
  rw [run_append, undoPair] at e
  rw [run_append, ← e, ← run_append]
  exact done

end Fto.Construct23
#print axioms Fto.Construct23.splice
