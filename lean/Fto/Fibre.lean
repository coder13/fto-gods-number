import Fto.Orbit

namespace Fto.Fibre

/-- Only the 36 noncorner labels are relevant for base membership. -/
def sameBase (s t : State) : Prop := ∀ i : Site, 24 ≤ i.val → s i = t i

def sameCorners (s t : State) : Prop := ∀ i : Site, i.val < 24 → s i = t i

/-- A base may be given any dummy corner labels. -/
def join (b c : State) : State := fun i => if i.val < 24 then c i else b i

/-- A table need only contain the frames and be closed under the 16 corner moves. -/
structure Table (C : State → Prop) : Prop where
  frame : ∀ r, ∃ c, C c ∧ sameCorners (Orbit.frame r) c
  closed : ∀ c, C c → ∀ m, ∃ d, C d ∧ sameCorners (step c m) d

set_option maxHeartbeats 16000000

private theorem moveCorner : ∀ m (i : Site), i.val < 24 → (src m i).val < 24 := by
  decide +kernel

private theorem symBase : ∀ k (i : Site), 24 ≤ i.val → 24 ≤ (Orbit.pos k i).val := by
  decide +kernel

private def back (k : Orbit.Generator) (s : State) :=
  if k.val = 0 ∨ k.val = 2 then Orbit.act k (Orbit.act k s) else Orbit.act k s

private theorem cancel (k : Orbit.Generator) {s : State} (h : ∀ i, s i < 60) :
    Orbit.act k (back k s) = s := by
  have hp : ∀ k : Orbit.Generator, ∀ i, if k.val = 0 ∨ k.val = 2 then
      Orbit.pos k (Orbit.pos k (Orbit.pos k i)) = i else Orbit.pos k (Orbit.pos k i) = i := by
    decide +kernel
  have hc : ∀ k : Orbit.Generator, ∀ i : Site, if k.val = 0 ∨ k.val = 2 then
      Orbit.col k (Orbit.col k (Orbit.col k i.val)) = i.val else
      Orbit.col k (Orbit.col k i.val) = i.val := by
    decide +kernel
  funext i
  have p := hp k i
  have c := hc k ⟨s i,h i⟩
  unfold back
  split <;> rename_i e <;> simp only [e, ↓reduceIte] at p c <;>
    unfold Orbit.act <;> rw [p] <;> exact c

private theorem mapBase (k : Orbit.Generator) {s t : State} (h : sameBase s t) :
    sameBase (Orbit.act k s) (Orbit.act k t) :=
  fun i hi => congrArg _ (h _ (symBase k i hi))

private def framed (s : State) := ∃ r w, run (Orbit.frame r) w = s

private theorem mapFrame (k : Orbit.Generator) {s : State} (h : framed s) :
    framed (Orbit.act k s) := by
  obtain ⟨r,w,rfl⟩ := h
  refine ⟨Orbit.rot k r, w.map (Orbit.mv k), ?_⟩
  rw [Orbit.equiv, show Orbit.act k (Orbit.frame r) = _ from funext (Orbit.correct k r)]

private theorem corners {C : State → Prop} (ht : Table C) {s : State} (h : framed s) :
    ∃ c, C c ∧ sameCorners s c := by
  obtain ⟨r,w,rfl⟩ := h
  suffices ∀ w : List Move, ∀ t, (∃ c, C c ∧ sameCorners t c) →
      ∃ c, C c ∧ sameCorners (run t w) c from this w _ (ht.frame r)
  intro w
  induction w with
  | nil => exact fun _ h => h
  | cons m w ih =>
    rintro t ⟨c,hc,he⟩
    obtain ⟨d,hd,hd'⟩ := ht.closed c hc m
    exact ih (step t m) ⟨d,hd,fun i hi => (he _ (moveCorner m i hi)).trans (hd' i hi)⟩

private theorem bounded {s : State} (h : framed s) : ∀ i, s i < 60 := by
  obtain ⟨r,w,rfl⟩ := h
  suffices ∀ w : List Move, ∀ t, (∀ i, t i < 60) → ∀ i, run t w i < 60 from
    this w _ (fun _ => (by decide +kernel : ∀ i, solved i < 60) _)
  intro w
  induction w with
  | nil => exact fun _ h => h
  | cons m w ih => exact fun t h => ih (step t m) fun i => h (src m i)

/-- To cover all legal targets over a union of base orbits, check one full
corner table per orbit representative. Rotations may change the solved frame. -/
theorem reduce {B C : State → Prop} {n : Nat} (ht : Table C)
    (bases : ∀ b, B b → ∀ i, b i < 60)
    (checked : ∀ b, B b → ∀ c, C c → within (join b c) n)
    {t s : State} (orbit : Orbit.From B t) (hb : sameBase s t) (hs : legal s) :
    within s n := by
  have hf : framed s := by
    obtain ⟨w,hw⟩ := hs
    exact ⟨0,w,by rw [show Orbit.frame 0 = solved from funext
      (by decide +kernel : ∀ i, Orbit.frame 0 i = solved i),hw]⟩
  clear hs
  induction orbit generalizing s with
  | @start b h =>
    obtain ⟨c,hc,he⟩ := corners ht hf
    have eq : join b c = s := by
      funext i
      unfold join
      split
      · exact (he _ ‹_›).symm
      · exact (hb _ (by omega)).symm
    rw [← eq]
    exact checked b h c hc
  | @change u k hu ih =>
    have hback : framed (back k s) := by
      unfold back
      split
      · exact mapFrame k (mapFrame k hf)
      · exact mapFrame k hf
    have hbase : sameBase (back k s) u := by
      have eq : back k (Orbit.act k u) = Orbit.act k (back k u) := by
        unfold back
        split <;> rfl
      have h : ∀ i, u i < 60 := by
        clear ih hb hf hback eq s
        induction hu with
        | start h => exact bases _ h
        | change g _ ih =>
          exact fun i => (by decide +kernel : ∀ g (j : Site), Orbit.col g j.val < 60)
            g ⟨_,ih (Orbit.pos g i)⟩
      rw [← cancel k h, ← eq]
      unfold back
      split
      · exact mapBase k (mapBase k hb)
      · exact mapBase k hb
    exact cancel k (bounded hf) ▸ Orbit.preserves k (ih hbase hback)
end Fto.Fibre
