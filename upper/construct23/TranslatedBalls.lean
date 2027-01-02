import ArrivalUnion

/-! Sparse-complement certificates for translated cost balls. The action
    laws are explicit premises. No distance lower bound is needed. -/
namespace Fto.Construct23.TranslatedBalls
open Fto Fto.Construct23.ArrivalUnion

structure Action (G : Type) where
  act : State → G → State
  mul : G → G → G
  inv : G → G
  compose : ∀ s a b, act (act s a) b = act s (mul a b)
  cancel : ∀ a b, mul a (mul (inv a) b) = b
  word : G → List Move
  realizes : ∀ s g, run s (word g) = act s g

namespace Action
variable {G I : Type} (a : Action G)

theorem route (root start : State) (head : List Move) (offset g : G)
    (hs : goal start) (anchor : run start head = a.act root offset)
    (cost : head.length + (a.word (a.mul (a.inv offset) g)).length ≤ 23) :
    within (a.act root g) 23 := by
  let w := a.word (a.mul (a.inv offset) g)
  have endEq : run start (head ++ w) = a.act root g := by
    rw [run_append, anchor]
    change run (a.act root offset) (a.word (a.mul (a.inv offset) g)) = _
    rw [a.realizes, a.compose, a.cancel]
  refine ⟨back (head ++ w), ?_, ?_⟩
  · simpa only [back_length, List.length_append] using cost
  · rw [← endEq, undo]
    exact hs

/-- A cheap origin ball handles its complement. Only its listed holes
    need another arrival. The relative word is priced with the new head. -/
theorem sparse (root baseStart : State) (baseHead : List Move)
    (start : I → State) (head : I → List Move) (offset : I → G)
    (baseGoal : goal baseStart) (baseAnchor : run baseStart baseHead = root)
    (headGoal : ∀ i, goal (start i))
    (headAnchor : ∀ i, run (start i) (head i) = a.act root (offset i))
    (radius : Nat) (baseCost : baseHead.length + radius ≤ 23)
    (holes : List G)
    (near : ∀ g, g ∉ holes → (a.word g).length ≤ radius)
    (fill : ∀ g ∈ holes, ∃ i, (head i).length +
       (a.word (a.mul (a.inv (offset i)) g)).length ≤ 23) :
    ∀ g, within (a.act root g) 23 := by
  classical
  intro g
  by_cases h : g ∈ holes
  · obtain ⟨i,hi⟩ := fill g h
    exact a.route root (start i) (head i) (offset i) g (headGoal i) (headAnchor i) hi
  · have endEq : run baseStart (baseHead ++ a.word g) = a.act root g := by
      rw [run_append, baseAnchor, a.realizes]
    refine ⟨back (baseHead ++ a.word g), ?_, ?_⟩
    · simp only [back_length, List.length_append]
      have := near g h
      omega
    · rw [← endEq, undo]
      exact baseGoal

theorem region (R : State → Prop) (root : State)
    (all : ∀ g, within (a.act root g) 23)
    (included : ∀ s, R s → ∃ g, a.act root g = s) :
    ∀ s, R s → within s 23 := by
  intro s hs
  obtain ⟨g,hg⟩ := included s hs
  exact hg ▸ all g
end Action

#print axioms Action.route
#print axioms Action.sparse
#print axioms Action.region
end Fto.Construct23.TranslatedBalls
