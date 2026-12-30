import Fto.Lower.Reverse
import Fto.Symmetry

/-! Why taking a minimum over 576 images is a valid filter key.
All group reasoning uses the six native generators. -/
namespace Fto.Lower
open Orbit

def Bounded (s : State) := ∀ i, s i < 60

private theorem descendants (r : Fin 12) (w : List Move) : Bounded (run (frame r) w) := by
  have h : ∀ (s : State), Bounded s → Bounded (run s w) := by
    induction w with
    | nil => exact fun _ e => e
    | cons m w ih => exact fun s e => ih (step s m) fun i => e (src m i)
  exact h _ ((by decide +kernel : ∀ r i, frame r i < 60) r)

theorem block : ∀ k i, (pos k i).val < 24 ↔ i.val < 24 := by decide +kernel

theorem bounded_act (k : Generator) {s : State} (hs : Bounded s) :
    Bounded (act k s) := by
  intro i
  exact (by decide +kernel : ∀ k (j : Site), col k j.val < 60) k ⟨_,hs (pos k i)⟩

private theorem bounded_body {s : State} (hs : Bounded s) : Bounded (body s) := by
  intro i
  unfold body
  split
  · decide
  · exact hs i

/-- Generators 0 and 2 have order three, the others order two. -/
private def third (k : Generator) := k == 0 || k == 2

private theorem invPos : ∀ k i,
    (if third k then pos k (pos k (pos k i)) else pos k (pos k i)) = i := by
  decide +kernel

private theorem invCol : ∀ k (j : Site),
    (if third k then col k (col k (col k j.val)) else col k (col k j.val)) = j.val := by
  decide +kernel

def Related (s t : State) := From (· = s) t

private theorem back (k : Generator) {s : State} (hs : Bounded s) : Related (act k s) s := by
  have start : Related (act k s) (act k (act k s)) := .change k (.start rfl)
  have h : (if third k then act k (act k (act k s)) else act k (act k s)) = s := by
    funext i
    have p := invPos k i
    have c := invCol k ⟨s i,hs i⟩
    cases ht : third k <;> simp [ht] at p c ⊢ <;> simp [act,p,c]
  split at h
  · exact Eq.mp (congrArg (Related (act k s)) h) (.change k start)
  · exact Eq.mp (congrArg (Related (act k s)) h) start

theorem connect {s t u : State} (h : Related s t) (g : Related t u) : Related s u := by
  induction g with
  | start e => exact e.symm ▸ h
  | change k _ ih => exact .change k ih

theorem symm {s t : State} (hs : Bounded s) (h : Related s t) : Related t s := by
  suffices Bounded t ∧ Related t s from this.2
  induction h with
  | start e => subst_vars; exact ⟨hs,.start rfl⟩
  | change k _ ih => exact ⟨bounded_act k ih.1,connect (back k ih.1) ih.2⟩

/-- A transporter s → t can be chosen arbitrarily. The images with the
same edge row as t are exactly the images from t under its edge stabilizer.
Use an actual edge row, or a rank injective on the edge orbit. -/
theorem ties {s t : State} (hs : Bounded s) (ht : Related s t)
    {α : Type} (edge : State → α) (u : State) :
    (Related s u ∧ edge u = edge t) ↔ (Related t u ∧ edge u = edge t) :=
  ⟨fun h => ⟨connect (symm hs ht) h.1,h.2⟩,fun h => ⟨connect ht h.1,h.2⟩⟩

theorem body_act {s t : State} (h : body s = body t) (k : Generator) :
    body (act k s) = body (act k t) := by
  funext i
  by_cases hi : i.val < 24
  · simp [body,hi]
  · have e := congrFun h (pos k i)
    simp [body,block,hi] at e
    simp [body,act,hi,e]

private theorem replace_body {s t u : State} (e : body s = body t) (h : Related s u) :
    ∃ v, Related t v ∧ body u = body v := by
  induction h with
  | start eq => exact ⟨t,.start rfl,eq.symm ▸ e⟩
  | change k _ ih =>
    obtain ⟨v,hv,b⟩ := ih
    exact ⟨act k v,.change k hv,body_act b k⟩

/-- score can be the pair (edge rank, centre hash). -/
def images {α : Type} (score : State → α) (s : State) (x : α) :=
  ∃ a : Symmetry.Index, score (body (Symmetry.act a s)) = x

private theorem images_body {α : Type} (score : State → α) {s : State} (hs : Bounded s)
    (x : α) : images score (body s) x ↔ ∃ u, Related s u ∧ score (body u) = x := by
  have bb : body (body s) = body s := by funext i; by_cases e : i.val < 24 <;> simp [body,e]
  constructor
  · rintro ⟨a,e⟩
    obtain ⟨v,hv,b⟩ := replace_body bb (Symmetry.generated (bounded_body hs) a)
    exact ⟨v,hv,by rw [← b,e]⟩
  · rintro ⟨u,hu,e⟩
    obtain ⟨v,hv,b⟩ := replace_body bb.symm hu
    obtain ⟨a,rfl⟩ := (Symmetry.orbit_iff (bounded_body hs)).mp hv
    exact ⟨a,by rw [← b,e]⟩

/-- Any test of the set of scores is stable. In particular one can hash
the lexicographic minimum and query a Bloom filter at that hash. -/
theorem stable_images {α : Type} (score : State → α) (test : (α → Prop) → Prop) :
    Stable (fun b => test (images score b)) := by
  intro k r w h
  have hs := descendants r w
  have eq : images score (body (act k (run (frame r) w))) =
      images score (body (run (frame r) w)) := by
    funext x
    apply propext
    rw [images_body score (bounded_act k hs), images_body score hs]
    constructor
    · rintro ⟨u,g,e⟩
      exact ⟨u,connect (.change k (.start rfl)) g,e⟩
    · rintro ⟨u,g,e⟩
      exact ⟨u,connect (back k hs) g,e⟩
  exact eq ▸ h

end Fto.Lower
