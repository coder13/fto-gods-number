import Fto.Lower.TwoFronts

/-! A target-independent left search on site maps, for use even when
centres of the same solved colour have different colours in the target.
Only the action on *all* target labels permits a map to be discarded.
The links, finite target lists and the separation test are inputs. -/
namespace Fto.Lower.LiftedJoin
open TwoFronts

abbrev Map := Site → Site
abbrev Layers := Nat → Map → Prop

/-- Every admitted orientation of this target is instantiated at each map. -/
def instantiate (L : Layers) (T : State → Prop) : Rows :=
  fun n x => ∃ p, L n p ∧ ∃ t, T t ∧ x = t ∘ p

/-- The transition performs a move, changes the site frame by b, then
uses A to relabel the domain. No reference to any target colours. -/
def Links (L : Layers) (d : Nat) (admit : Map → Map → Prop) :=
  ∀ i, i < d → ∀ p, L i p → ∀ m : Move, ∃ A b, admit A b ∧
    let q := A ∘ p ∘ src m ∘ b
    L (i-1) q ∨ L i q ∨ L (i+1) q

/-- Colour changes may depend on t. A further pure recolouring can put
the first edge back into the chosen orientation without changing b. -/
def Closed (T : State → Prop) (admit : Map → Map → Prop) :=
  ∀ A b, admit A b → ∀ t, T t → ∃ u, T u ∧ ∃ g : Symmetry.Index,
    Symmetry.pos g = b ∧ ∀ j, u (A j) = Symmetry.col g (t j)

variable {L : Layers} {T : State → Prop} {admit : Map → Map → Prop}
  {d : Nat} {R : Rows} {s : State}

theorem cover (links : Links L d admit) (closed : Closed T admit)
    (bound : ∀ t, T t → Bounded t) : Cover (instantiate L T) d := by
  constructor
  rintro i hi x ⟨p,hp,t,ht,rfl⟩ m
  obtain ⟨A,b,ha,hq⟩ := links i hi p hp m
  obtain ⟨u,hu,g,rfl,eq⟩ := closed A b ha t ht
  let q := A ∘ p ∘ src m ∘ Symmetry.pos g
  refine ⟨u ∘ q,?_,?_⟩
  · have e : u ∘ q = Symmetry.act g (step (t ∘ p) m) := by
      funext j
      exact eq _
    rw [e]
    exact Symmetry.generated (fun j => bound t ht _) g
  · have make {n : Nat} (hn : L n q) : instantiate L T n (u ∘ q) :=
      ⟨q,hn,u,hu,rfl⟩
    rcases hq with h|h|h
    · exact .inl (make h)
    · exact .inr (.inl (make h))
    · exact .inr (.inr (make h))

/-- Share the left map graph across candidates. Only the label closure
and the matching checks need to be supplied for a new target. -/
theorem exclude23 (links : Links L 11 admit) (closed : Closed T admit)
    (bound : ∀ t, T t → Bounded t) (start : L 0 id) (member : T s)
    (right : Cover R 11) (goals : Goals R)
    (zero : Apart (instantiate L T) R 11 11)
    (one : NoBridge (instantiate L T) R 11 11)
    (hs : legal s) : ¬ within s 23 ∧ ¬ upper 23 := by
  have root : Root (instantiate L T) s := ⟨s,⟨id,start,s,member,rfl⟩,.start rfl⟩
  have no := exclude_one (cover links closed bound) right root goals zero one
  exact ⟨no, fun up => no (up s hs)⟩

#print axioms cover
#print axioms exclude23
end Fto.Lower.LiftedJoin
