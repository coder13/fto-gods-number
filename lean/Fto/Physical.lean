import Fto.Destinations
import Fto.JoinProof

/- The statements below do not mention a slot number, distance table,
    or a correspondence with a solver. Targets are the native projections
    of 27 particular finite words from the solved position. -/
namespace Fto.Physical
open Projection

inductive Path : Nat → Projection.Class → Projection.Class → Prop
  | stop (p) : Path 0 p p
  | more {n p q t} : neighbor p q → Path n q t → Path (n+1) p t

theorem realize {p q : Projection.Class} {n : Nat} (h : Path n p q) (b : Side)
    (s : State) (hp : canon (b,s) = p) :
    ∃ w : List Move, w.length = n ∧ canon (b,run s w) = q := by
  induction h generalizing s with
  | stop _ => exact ⟨[],rfl,hp⟩
  | more edge _ ih =>
    rw [← hp] at edge
    obtain ⟨m,he⟩ := liftClass edge
    obtain ⟨w,hw,ht⟩ := ih (step s m) he
    exact ⟨m::w,by simp [hw],ht⟩

theorem projectWord (b : Side) (s : State) (w : List Move) :
    Path w.length (canon (b,s)) (canon (b,run s w)) := by
  induction w generalizing s with
  | nil => exact .stop _
  | cons m w ih => exact .more ⟨(b,s),m,rfl,rfl⟩ (ih (step s m))

def budget (j : Label) := if (76929280 : Nat).testBit j.val then 10 else 9

def reaches (p : Projection.Class) :=
  ∃ j n, n ≤ budget j ∧ Path n p (target j)

theorem reaches_iff (b : Side) (s : State) :
    reaches (canon (b,s)) ↔
    ∃ j, ∃ w : List Move, w.length ≤ budget j ∧ canon (b,run s w) = target j := by
  constructor
  · rintro ⟨j,n,hn,h⟩
    obtain ⟨w,hw,hq⟩ := realize h b s rfl
    exact ⟨j,w,hw.symm ▸ hn,hq⟩
  · rintro ⟨j,w,hw,hq⟩
    exact ⟨j,w.length,hw,hq ▸ projectWord b s w⟩

def oriented (t : State) := ∃ v, legal v ∧ Orbit.From (· = v) t

/-- Each implication concerns just one checkerboard. It suffices to
    overestimate which projections have no permitted entrance. -/
structure Entrances : Prop where
  first : ∀ s, legal s → ¬ reaches (canon (false,s)) →
    ∃ g : Symmetry.Index, ∃ u, Join.left u ∧ Same false u (Symmetry.act g s)
  second : ∀ t, oriented t → ¬ reaches (canon (true,t)) → Join.right t

theorem direct (h : Entrances) {s : State} (hs : legal s)
    (hn : ¬ ∃ b, reaches (canon (b,s))) : within s 32 := by
  obtain ⟨g,u,hu,ha⟩ := h.first s hs (fun e => hn ⟨false,e⟩)
  have hg := Symmetry.generated (Symmetry.legal_labels hs) g
  obtain ⟨_,valid,miss,back⟩ := OneSide.normalizeFor reaches hs hn hg
  obtain ⟨e,he⟩ := OneSide.exactEdges ha valid
  have hb := h.second _ ⟨s,hs,hg⟩ (fun e => miss ⟨true,e⟩)
  exact Fibre.allCorners hs (back (Join.sound Join.verified u hu e _ ha.1 he hb))

def Finishes := ∀ j b t, legal t → canon (b,t) = target j → within t (32 - budget j)

/-- A physical reduction with two explicit outstanding mathematical inputs. -/
theorem reduce32 (h : Entrances) (f : Finishes) : upper 32 := by
  intro s hs
  by_cases hn : ∃ b, reaches (canon (b,s))
  · obtain ⟨b,hb⟩ := hn
    obtain ⟨j,w,hw,ht⟩ := (reaches_iff b s).mp hb
    have bound : budget j ≤ 10 := by unfold budget; split <;> decide
    exact prepend (f j b _ (legal_run hs w) ht) (by omega)
  · exact direct h hs hn
end Fto.Physical
