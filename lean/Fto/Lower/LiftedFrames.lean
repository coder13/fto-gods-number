import Fto.Lower.LiftedJoin

/-! The concrete changes of frame used by the lifted map graph. At each
left transition it suffices to retain the ordinary images of the target
whose first edge is 24. No assumption of monochromatic centres is used. -/
namespace Fto.Lower.LiftedFrames
open Orbit LiftedJoin TwoFronts
set_option maxHeartbeats 40000000
set_option maxRecDepth 8192

def Edge (v : Nat) := 24 ≤ v ∧ v < 36
instance (v : Nat) : Decidable (Edge v) := by unfold Edge; infer_instance
def Edges (t : State) := ∀ i : Site, Edge i.val → Edge (t i)
def Labels (s t : State) := Related s t ∧ Bounded t ∧ Edges t ∧ t 24 = 24

/-- For a pure rotation the domain does not change. For a generator
fixing solved, its inverse site map acts on the other end of a lift. -/
def inner (k : Generator) (j : Site) := if k.val < 2 then j else pos k j

inductive Frame : Map → Map → Prop where
  | start : Frame id id
  | change {A b : Map} (k : Generator) (a : Map)
      (inv : ∀ j, inner k (a j) = j) (prev : Frame A b) :
      Frame (a ∘ A) (b ∘ pos k)

private def restore (v : Nat) : Symmetry.Index :=
  match v with
  | 24 => (0,0) | 25 => (11,37) | 26 => (1,5) | 27 => (9,18)
  | 28 => (10,34) | 29 => (2,2) | 30 => (4,24) | 31 => (5,16)
  | 32 => (3,1) | 33 => (7,25) | 34 => (6,9) | _ => (8,6)

private theorem restored {v : Nat} (hv : Edge v) :
    let r := restore v
    (∀ i, Symmetry.pos r i = i) ∧ Symmetry.col r v = 24 ∧
    (∀ i : Site, Symmetry.col r i.val < 60) ∧
    (∀ i : Site, Edge i.val → Edge (Symmetry.col r i.val)) :=
  (by decide +kernel : ∀ j : Site, Edge j.val →
    (∀ i, Symmetry.pos (restore j.val) i = i) ∧
    Symmetry.col (restore j.val) j.val = 24 ∧
    (∀ i : Site, Symmetry.col (restore j.val) i.val < 60) ∧
    (∀ i : Site, Edge i.val → Edge (Symmetry.col (restore j.val) i.val))) ⟨v,by unfold Edge at hv; omega⟩ hv

private theorem changed {s t : State} (ht : Labels s t) (k : Generator) (a : Map)
    (inv : ∀ j, inner k (a j) = j) :
    ∃ u, Labels s u ∧ ∀ p : Map, Related (t ∘ p) (u ∘ (a ∘ p ∘ pos k)) := by
  obtain ⟨rel,bound,edges,_⟩ := ht
  let v : State := fun i => col k (t (inner k i))
  have vr : Related s v := by
    by_cases h : k.val < 2
    · have vt : v = t := by
        funext i
        exact (by decide +kernel : ∀ k : Generator, k.val < 2 → ∀ j : Site,
          col k j.val = j.val) k h ⟨t (inner k i),bound _⟩ |>.trans
            (congrArg t (by simp [inner,h]))
      rw [vt]
      exact rel
    · have vt : v = act k t := by funext i; simp [v,inner,h,act]
      rw [vt]
      exact .change k rel
  have vb : Bounded v := fun i =>
    (by decide +kernel : ∀ k (j : Site), col k j.val < 60) k ⟨_,bound (inner k i)⟩
  have ve : Edges v := by
    intro i hi
    exact (by decide +kernel : ∀ k (j : Site), Edge j.val → Edge (col k j.val))
      k ⟨_,bound (inner k i)⟩ (edges _ ((by decide +kernel : ∀ k i, Edge i.val →
        Edge (inner k i).val) k i hi))
  let r := restore (v 24)
  obtain ⟨site,first,range,edge⟩ := restored (ve 24 (by decide))
  refine ⟨Symmetry.act r v,⟨connect vr (Symmetry.generated vb r),?_,?_,?_⟩,?_⟩
  · exact fun i => range ⟨_,vb (Symmetry.pos r i)⟩
  · intro i hi
    change Edge (Symmetry.col (restore (v 24)) (v (Symmetry.pos (restore (v 24)) i)))
    rw [site]
    exact edge ⟨_,vb i⟩ (ve i hi)
  · change Symmetry.col (restore (v 24)) (v (Symmetry.pos (restore (v 24)) 24)) = _
    rw [site,first]
  · intro p
    have eq : Symmetry.act r v ∘ (a ∘ p ∘ pos k) = Symmetry.act r (act k (t ∘ p)) := by
      funext i
      simp only [Function.comp_apply,Symmetry.act,r,site,v,inv,act]
    rw [eq]
    exact connect (.change k (.start rfl)) (Symmetry.generated
      (bounded_act k (fun i => bound (p i))) r)

theorem transfer {A b : Map} (h : Frame A b) {s t : State} (ht : Labels s t) :
    ∃ u, Labels s u ∧ ∀ p : Map, Related (t ∘ p) (u ∘ (A ∘ p ∘ b)) := by
  induction h with
  | start => exact ⟨_,ht,fun _ => .start rfl⟩
  | change k a inv _ ih =>
    obtain ⟨v,hv,ev⟩ := ih
    obtain ⟨u,hu,eu⟩ := changed hv k a inv
    exact ⟨u,hu,fun p => connect (ev p) (eu _)⟩

theorem cover {L : Layers} {d : Nat} (h : Links L d Frame) (s : State) :
    Cover (instantiate L (Labels s)) d := by
  constructor
  rintro i hi x ⟨p,hp,t,ht,rfl⟩ m
  obtain ⟨A,b,frame,hq⟩ := h i hi p hp m
  obtain ⟨u,hu,tr⟩ := transfer frame ht
  let q := A ∘ p ∘ src m ∘ b
  refine ⟨u ∘ q,tr (p ∘ src m),?_⟩
  have make {n : Nat} (hn : L n q) : instantiate L (Labels s) n (u ∘ q) :=
    ⟨q,hn,u,hu,rfl⟩
  rcases hq with e|e|e
  · exact .inl (make e)
  · exact .inr (.inl (make e))
  · exact .inr (.inr (make e))

/-- Any legal state can be put in the first-edge convention. -/
theorem normalizeStart {s : State} (hs : legal s) : ∃ u, Labels s u := by
  have be := Symmetry.legal_labels hs
  have e : Edges s := by
    clear be
    obtain ⟨w,rfl⟩ := hs
    have aux : ∀ t, Edges t → Edges (run t w) := by
      induction w with
      | nil => exact fun t h => h
      | cons m w ih =>
        intro t ht
        exact ih (step t m) (fun i hi => ht _ ((by decide +kernel :
          ∀ m i, Edge i.val → Edge (src m i).val) m i hi))
    exact aux _ (by unfold Edges; decide +kernel)
  let r := restore (s 24)
  obtain ⟨site,first,range,edge⟩ := restored (e 24 (by decide))
  refine ⟨Symmetry.act r s,Symmetry.generated be r,?_,?_,?_⟩
  · exact fun i => range ⟨_,be (Symmetry.pos r i)⟩
  · intro i hi
    simp only [Symmetry.act,r,site]
    exact edge ⟨_,be i⟩ (e i hi)
  · simp only [Symmetry.act,r,site,first]

#print axioms cover
end Fto.Lower.LiftedFrames
