import Fto.StartFacts
import Fto.DeepShort

namespace Fto.Physical.RouteAction
open Algebra Projection Coverage Uniform Refinement DeepUniform KeyBatch

set_option maxHeartbeats 8000000
set_option maxRecDepth 8192

/-- A route and one endpoint symmetry determine the source site read
at every destination. No initial corner or B colour enters this map. -/
def source (q : Route) (g : Symmetry.Index) (j : Site) :=
  pull q.word (Symmetry.pos g j)

def other (mirror : Bool) (i : Tip) := if mirror then Algebra.flip i else i

/-- A reflection changes the pairing of the two rows of corner
stickers. It can read the second row at the opposite tip of the
same corner. The first row still determines the B-centre gather. -/
structure Tips (q : Route) (g : Symmetry.Index) (n : Perm) where
  srcTip : Gather
  mirror : Bool
  sites : ∀ i,
    source q g (tipSite 0 i) = tipSite 0 (srcTip i) ∧
    source q g (tipSite 1 i) = tipSite 1 (other mirror (srcTip i)) ∧
    source q g (tipSite 2 i) = tipSite 2 (q.d (srcTip i))
  labels : ∀ j,
    Symmetry.col g (solved (tipSite 0 j)) = solved (tipSite 0 (n.inv j)) ∧
    Symmetry.col g (solved (tipSite 1 (other mirror j))) = solved (tipSite 1 (n.inv j))

def Rings (u : State) (q : Route) (e : Lift) (g : Symmetry.Index) (d : Edge) :=
  ∀ r f i, let j := source q g (ringSite r f i)
    (edge j ∨ centre false j) ∧
    Symmetry.col g (OneSide.shift u e j) = ringState (q.shape e) (ringSite r f (i + offset d f))

variable {u : State} {q : Route} {g : Symmetry.Index} {n : Perm}
  {x : Colours} {ci : Gather} {e : Lift} {d : Edge}

def endpoint (u : State) (q : Route) (g : Symmetry.Index) (x : Colours) (ci : Gather) (e : Lift) :=
  Symmetry.act g (run (start u x ci e) q.word)

theorem read (j : Site) : endpoint u q g x ci e j =
    Symmetry.col g (start u x ci e (source q g j)) := by
  unfold endpoint Symmetry.act source
  rw [readPull]

theorem ringAction (h : Rings u q e g d) :
    shiftedRings (ringState (q.shape e)) (endpoint u q g x ci e) d := by
  intro r f i
  obtain ⟨valid,correct⟩ := h r f i
  rw [read,startRing _ valid]
  exact correct

theorem pullOther (hs : legal (start u x ci e)) (b : Bool) (i : Tip) :
    pullAt ci (other b i) = other b (pullAt ci i) := by
  obtain ⟨a,_,_,hc⟩ := matchCorners (toFrame ⟨_,hs,.start rfl⟩) 0
  have small : ∀ j, (tipSite 0 j).val < 24 ∧ (tipSite 1 j).val < 24 := by decide +kernel
  have unique : ∀ j k, solved (tipSite 0 j) = solved (tipSite 0 k) →
      solved (tipSite 1 j) = solved (tipSite 1 k) → j = k := by decide +kernel
  unfold turns at hc
  have pullEq (j) : cWord a j = pullAt ci j := by
    apply unique
    · rw [← tips a solved,hc _ (small j).1,startTip 0 (by decide)]
    · rw [← tips a solved,hc _ (small j).2,startTip 1 (by decide)]
  rw [← pullEq,← pullEq]
  cases b
  · rfl
  · exact c_flip a i

private theorem extract (t : Tips q g n) (hs : legal (start u x ci e))
    {s : State} (corner : Fibre.sameCorners s solved) {a : Block}
    (ha : run s (turns a) = endpoint u q g x ci e) :
    bColours s = Symmetry.col g ∘ (x ∘ q.d ∘ ci) ∘ n.val := by
  have eq (r : Fin 3) (i : Tip) :
      s (tipSite r (cWord a i)) = Symmetry.col g (start u x ci e (source q g (tipSite r i))) := by
    rw [← tips a s r i,← read,← ha]
    rfl
  have small : ∀ i, (tipSite 0 i).val < 24 ∧ (tipSite 1 i).val < 24 := by decide +kernel
  have unique : ∀ i j, solved (tipSite 0 i) = solved (tipSite 0 j) →
      solved (tipSite 1 i) = solved (tipSite 1 j) → i = j := by decide +kernel
  have sourceEq (i : Tip) : n.val (cWord a i) = pullAt ci (t.srcTip i) := by
    have l := eq 0 i
    have r := eq 1 i
    rw [corner _ (small _).1,(t.sites i).1,startTip 0 (by decide),(t.labels _).1] at l
    rw [corner _ (small _).2,(t.sites i).2.1,startTip 1 (by decide),pullOther hs,(t.labels _).2] at r
    rw [unique _ _ l r,n.cancel]
  funext j
  let i := cWord (back a) j
  have hi : cWord a i = j := c_back a j
  have b := eq 2 i
  rw [(t.sites i).2.2,startB] at b
  change s (tipSite 2 j) = Symmetry.col g (x (q.d (ci (n.val j))))
  rw [← hi,sourceEq,ciPull hs]
  exact b

/-- The same site comparisons work for every legal initial completion.
Stripping off an A word recovers the exact key, including its colours. -/
theorem identifies (t : Tips q g n) (rings : Rings u q e g d)
    (hs : legal (start u x ci e)) :
    ∃ a : Block, balanced (Symmetry.col g ∘ (x ∘ q.d ∘ ci) ∘ n.val) ∧
      Orbit.From (· = run (start u x ci e) q.word)
        (run (keyState (q.shape e) (Symmetry.col g ∘ (x ∘ q.d ∘ ci) ∘ n.val)) (turns a)) := by
  have hw := legal_run hs q.word
  have bound := (OneSide.normalizeFor (fun _ => False) hw (fun ⟨_,h⟩ => h) (.start rfl)).1
  have ho := Symmetry.generated bound g
  have frame : framed (endpoint u q g x ci e) := toFrame ⟨_,hw,ho⟩
  obtain ⟨s,hf,hc,hr,a,_,_,ha⟩ := strip frame (ringAction rings)
  have h := extract t hs hc ha
  refine ⟨a,h ▸ balancedB hf,?_⟩
  have key : baseKey (q.shape e) s := ⟨hf,hc,hr⟩
  rw [← h,decodeKey key,ha]
  exact ho

def Checked (u : State) (norm : Normalizers) (q : Route) :=
  ∀ e, ∀ w ∈ q.choices e, ∃ g n d, Nonempty (Tips q g n) ∧ Rings u q e g d ∧
    ∀ y, norm w y = Symmetry.col g ∘ y ∘ n.val

theorem realizes {norm : Normalizers} (ok : Checked u norm q) :
    Realizes (start u) norm q := by
  intro x ci e hs w hw
  obtain ⟨g,n,d,⟨t⟩,hr,hn⟩ := ok e w hw
  obtain ⟨a,_,ho⟩ := identifies t hr hs
  exact ⟨a,by rw [hn]; exact ho⟩

theorem entrance {norm : Normalizers} (ok : Checked u norm q)
    (short : Family.required .eleven (q.shape e) = true)
    (choice : ∃ w, w ∈ q.choices e) (hs : legal (start u x ci e)) :
    Entrance norm (start u x ci e) (x ∘ q.d ∘ ci) := by
  obtain ⟨w,hw⟩ := choice
  obtain ⟨g,n,d,⟨t⟩,hr,hn⟩ := ok e w hw
  obtain ⟨a,hb,ho⟩ := identifies t hr hs
  refine ⟨q.word,q.shape e,w,a,q.budget,?_⟩
  rw [hn]
  exact ⟨⟨short,hb⟩,ho⟩

end Fto.Physical.RouteAction
