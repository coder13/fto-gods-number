import Fto.Projection
import Fto.Direct

/- A rectangular table can give several slot numbers to the same physical
   projection when the centre pattern has a stabilizer. To lift a path we
   need only a map *from* the slots to physical classes. No choice of a
   canonical slot and no equality test on duplicate rows is required. -/
namespace Fto.Slots
open Projection

structure Map (a : Atlas) where
  atSlot : Slot → Class
  target : Label → Class
  stepOK : ∀ p q, a.adj p q → neighbor (atSlot p) (atSlot q)
  targetOK : ∀ q j, a.label q = some j → atSlot q = target j

variable {a : Atlas} (r : Map a)

/-- One representative move per used table edge suffices for every fibre.
    We need not assign the resulting state any particular slot number. -/
theorem route (hd : a.descent) (b : Side) (j : Label) (q : Slot) (s : State)
    (h : canon (b,s) = r.atSlot q) (hm : a.marked q j) :
    ∃ w : List Move, w.length = a.depth q ∧ canon (b,run s w) = r.target j := by
  generalize he : a.depth q = d
  induction d generalizing q s with
  | zero =>
    rcases hd _ _ hm with ⟨_,hj⟩ | ⟨_,_,hh,_⟩
    · exact ⟨[],rfl,h.trans (r.targetOK _ _ hj)⟩
    · omega
  | succ n ih =>
    rcases hd _ _ hm with ⟨hh,_⟩ | ⟨p,hp,hh,hm'⟩
    · omega
    have hn := r.stepOK _ _ hp
    rw [← h] at hn
    obtain ⟨m,hmv⟩ := liftClass hn
    obtain ⟨w,hw,hw'⟩ := ih p (step s m) hmv hm' (by omega)
    exact ⟨m::w,by simp [hw],hw'⟩

def covers (t : Class) (k : Nat) : Prop :=
  ∀ b s, legal s → canon (b,s) = t → within s k

def entrance (choose : Label → Prop) (s : State) : Prop :=
  ∃ b q j, canon (b,s) = r.atSlot q ∧ a.marked q j ∧
    (a.depth q ≤ 9 ∨ (a.depth q = 10 ∧ choose j))

/-- Works for either of the selected label sets. A representative proof
    can be any checked predicate on native states, including sliced batches. -/
theorem reduce32 (hd : a.descent) (choose : Label → Prop)
    {P : State → Prop}
    (direct : ∀ s, P s → within s 32)
    (filter : ∀ s, legal s → ¬ entrance r choose s → Orbit.From P s)
    (base : ∀ j, covers (r.target j) 23)
    (finish : ∀ j, choose j → covers (r.target j) 22) : upper 32 := by
  intro s hs
  by_cases h : entrance r choose s
  · obtain ⟨b,q,j,hq,hm,hbudget⟩ := h
    obtain ⟨w,hw,ht⟩ := route r hd b j q s hq hm
    rcases hbudget with hshort | ⟨he,hj⟩
    · exact prepend (base j b _ (legal_run hs w) ht) (by omega)
    · exact prepend (finish j hj b _ (legal_run hs w) ht) (by omega)
  · exact Orbit.expand direct _ (filter s hs h)
end Fto.Slots
