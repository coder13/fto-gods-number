import Fto.Lower.GlobalInverse

/-! A whole template is either scanned or omitted. For sufficiency we
only need to meet the two directions of each short scramble. Necessity
below concerns the stronger requirement of meeting every labelled lift. -/
namespace Fto.Lower.GlobalPairTypes
open Orbit

def Meets (keep : State → Prop) : Prop :=
  ∀ w, keep (run solved w) ∨ keep (run solved (undo w))

def Recorded (keep : State → Prop) (n : Nat) (x : State) : Prop :=
  ∃ w : List Move, ∃ r : Fin 12, w.length ≤ n ∧ normal w ∧ keep (run solved w) ∧
    (x = run (frame r) w ∨ x = run (frame r) (undo w))

theorem both_directions {keep : State → Prop} (meet : Meets keep) (n : Nat) (x : State) :
    within x n ↔ Recorded keep n x := by
  constructor
  · rintro ⟨u,l,r,e⟩
    have start := (run_eq _ _ _).mp e
    rcases meet u with left|right
    · obtain ⟨v,lv,nv,h,k⟩ := GlobalInverse.both u
      exact ⟨v,r,Nat.le_trans lv l,nv,by rwa [h],.inr (start.trans (k _).symm)⟩
    · obtain ⟨v,lv,nv,h,k⟩ := GlobalInverse.both (undo u)
      rw [undo_length] at lv
      exact ⟨v,r,Nat.le_trans lv l,nv,by rwa [h],.inl (start.trans (h _).symm)⟩
  · rintro ⟨w,l,h,n,_,e|e⟩
    · exact ⟨undo w,by rwa [undo_length],l,by rw [e,run_undo]; rfl⟩
    · exact ⟨w,h,l,(run_eq _ _ _).mpr e⟩

-- The overlap matrix counts the sites in each such cell. For the
-- inverse permutation there is a bijection to the transposed cell.
def Cell (home : Fin 12 → Fin 4) (f : Fin 12 → Fin 12) (i j : Fin 4) :=
  {s : Fin 12 // home s = i ∧ home (f s) = j}

def send (home : Fin 12 → Fin 4) {f g : Fin 12 → Fin 12}
    (cancel : ∀ s, g (f s) = s) {i j : Fin 4} (s : Cell home f i j) : Cell home g j i :=
  ⟨f s.val, s.property.2, by rw [cancel]; exact s.property.1⟩

theorem transpose_cell (home : Fin 12 → Fin 4) {f g : Fin 12 → Fin 12}
    (gf : ∀ s, g (f s) = s) (fg : ∀ s, f (g s) = s) (i j : Fin 4) :
    (∀ s : Cell home f i j, send home fg (send home gf s) = s) ∧
    (∀ s : Cell home g j i, send home gf (send home fg s) = s) :=
  ⟨fun s => Subtype.ext (gf s.val), fun s => Subtype.ext (fg s.val)⟩

section Patterns
variable {X : Type}

-- X is the set of partitions of twelve slots into triples. The admissible
-- maps are the actions on X of even slot permutations.
structure Atlas (allowed : (X → X) → Prop) (home ref : X) (member : X → Prop) where
  comp : ∀ f g, allowed f → allowed g → allowed (f ∘ g)
  exchange : ∃ v, allowed v ∧ v home = ref ∧ v ref = home
  out : ∀ x, member x → ∃ u, allowed u ∧ u home = home ∧ u ref = x
  back : ∀ x, member x → ∃ u, allowed u ∧ u home = home ∧ u x = ref

variable {allowed : (X → X) → Prop} {home ref : X} {member : X → Prop}

theorem bridge (a : Atlas allowed home ref member) {x y : X}
    (hx : member x) (hy : member y) :
    ∃ f, allowed f ∧ f x = home ∧ f home = y := by
  obtain ⟨u,hu,uh,ux⟩ := a.back x hx
  obtain ⟨v,hv,vh,vr⟩ := a.exchange
  obtain ⟨t,ht,th,tr⟩ := a.out y hy
  exact ⟨t ∘ v ∘ u,a.comp _ _ ht (a.comp _ _ hv hu),
    by simp only [Function.comp_apply,ux,vr,th],
    by simp only [Function.comp_apply,uh,vh,tr]⟩

-- The two sides can represent different face classes and different
-- reference patterns. Any pairing of equal types is possible.
theorem whole_side {ref' : X} {member' : X → Prop}
    (a : Atlas allowed home ref member) (b : Atlas allowed home ref' member')
    (left right : X → X → Prop)
    (meets : ∀ f g x y, allowed f → allowed g → f x = home → g y = home →
        left x y ∨ right (f home) (g home)) :
    (∀ x y, member x → member' y → left x y) ∨
    (∀ x y, member x → member' y → right x y) := by
  classical
  by_cases all : ∀ x y, member x → member' y → left x y
  · exact .inl all
  right
  intro s t hs ht
  apply Classical.byContradiction
  intro miss
  apply all
  intro x y hx hy
  obtain ⟨f,hf,fx,fs⟩ := bridge a hx hs
  obtain ⟨g,hg,gy,gt⟩ := bridge b hy ht
  exact (meets f g x y hf hg fx gy).resolve_right (by rwa [fs,gt])

end Patterns

#print axioms both_directions
#print axioms transpose_cell
#print axioms whole_side
end Fto.Lower.GlobalPairTypes
