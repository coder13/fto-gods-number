import Fto.JoinData

namespace Fto.Join
set_option maxRecDepth 2048
set_option maxHeartbeats 4000000
open Projection Fibre OneSide

/-- Record the occupied positions of each of the four B triples in cyclic
    order, starting at their least position. The key ignores cyclic offsets
    and retains the orientation of each triple. -/
private def locate (s : State) (n : Nat) : Nat :=
  if s 24 = n then 0 else if s 25 = n then 1 else if s 26 = n then 2 else
  if s 27 = n then 3 else if s 28 = n then 4 else if s 29 = n then 5 else
  if s 30 = n then 6 else if s 31 = n then 7 else if s 32 = n then 8 else
  if s 33 = n then 9 else if s 34 = n then 10 else if s 35 = n then 11 else 12

private def triple (s : State) (f : Face) : Nat :=
  let a := locate s (piece true f 0).val
  let b := locate s (piece true f 1).val
  let c := locate s (piece true f 2).val
  if a < b ∧ a < c then 256*a+16*b+c else
  if b < c then 256*b+16*c+a else 256*c+16*a+b

def key (s : State) :=
  let x : State := fun j => if edge j then s j else 0
  ((triple x 0 * 4096 + triple x 1)*4096 + triple x 2)*4096 + triple x 3

theorem key_equal {s t : State} (h : sameEdges s t) : key s = key t := by
  have he : (fun j => if edge j then s j else 0) = (fun j => if edge j then t j else 0) := by
    funext j
    split
    · exact h j ‹_›
    · rfl
  unfold key
  simp only [he]

-- Each record contains exactly six bytes of edge key followed by fifteen
-- bytes of native centre data at sites 45 through 59.
def scan (k : Nat) : Nat → Nat → List Nat
  | 0, _ => []
  | n+1, x =>
    if x = 0 then [] else
    let tail := scan k n (x >>> 168)
    if x % (2^48) = k then (((x >>> 48) % (2^120)) <<< 360) :: tail else tail

def lookup (k : Nat) := scan k maxBucket (buckets.getD (k % 509) 0)
def left (u : State) := ∃ r ∈ rows, u = readSite r.raw
def right (t : State) := ∃ v ∈ lookup (key t), sameCentre true (readSite v) t

def combine (u z v : State) : State := fun j =>
  if edge j then z j else if centre false j then u j else v j

private theorem recover {u z v t : State} (ha : sameCentre false u t)
    (he : sameEdges z t) (hb : sameCentre true v t) : sameBase t (combine u z v) := by
  have partition : ∀ j : Site, 24 ≤ j.val → ¬ edge j → ¬ centre false j → centre true j :=
    by decide +kernel
  intro j hj
  unfold combine
  split
  · exact (he j ‹_›).symm
  · split
    · exact (ha j ‹_›).symm
    · exact (hb j (partition j hj ‹_› ‹_›)).symm

def accepts (ts : List Tile) (s : State) (a : Cert) : Bool :=
  match ts[a.1]? with
  | none => false
  | some t => decide (∀ j : Site, 24 ≤ j.val → s j = Symmetry.act a.2 t.state j)

private theorem foundMatch {ts : List Tile} {s : State} {a : Cert}
    (h : accepts ts s a = true) :
    ∃ x ∈ ts, sameBase s (Symmetry.act a.2 x.state) := by
  unfold accepts at h
  split at h
  · exact Bool.false_ne_true h |>.elim
  · rename_i x hx
    have hp := of_decide_eq_true h
    exact ⟨x, List.mem_of_getElem? hx, hp⟩

/-- A finite list of A projections and a hashed set of compatible B
centres. Completeness of the lists is a separate premise. -/
structure Index where
  reps : List Row
  data : Array Nat
  depth : Nat

namespace Index

def find (d : Index) (k : Nat) := scan k d.depth (d.data.getD (k % 509) 0)
def first (d : Index) (u : State) := ∃ r ∈ d.reps, u = readSite r.raw
def second (d : Index) (t : State) :=
  ∃ v ∈ d.find (key t), sameCentre true (readSite v) t

def test (d : Index) (ts : List Tile) (r : Row) (e : Algebra.Edge) : Bool :=
  let u := readSite r.raw
  let z := shift u e
  (d.find (key z)).all fun v =>
    r.answers.any (accepts ts (combine u z (readSite v)))

theorem correct {d : Index} {ts : List Tile}
    (verified : ∀ r ∈ d.reps, ∀ e, d.test ts r e = true) :
    ∀ u, d.first u → ∀ e, ∀ t, sameCentre false u t → sameEdges (shift u e) t →
      d.second t → matchesRows ts t := by
  rintro _ ⟨r,hr,rfl⟩ e t ha he ⟨v,hv,hb⟩
  rw [← key_equal he] at hv
  have h := verified r hr e
  unfold test at h
  obtain ⟨a,_,hw⟩ := List.any_eq_true.mp (List.all_eq_true.mp h v hv)
  obtain ⟨x,hx,hmatch⟩ := foundMatch hw
  exact ⟨x, hx, a.2, fun j hj =>
    (recover ha he hb j hj).trans (hmatch j hj)⟩

end Index

def original : Index := ⟨rows,buckets,maxBucket⟩

def check := original.test tiles

theorem sound (verified : ∀ r ∈ rows, ∀ e, check r e = true) :
    ∀ u, left u → ∀ e, ∀ t, sameCentre false u t → sameEdges (shift u e) t →
      right t → matchesBase t :=
  Index.correct (d := original) (ts := tiles) verified
end Fto.Join
