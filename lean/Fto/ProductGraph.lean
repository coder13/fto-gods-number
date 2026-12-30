import Fto.SingleSideCore

namespace Fto.Physical.ProductGraph
open Projection SingleSide

abbrev C := Fin 1396
abbrev E := Fin 2956800
abbrev Gen := Fin 5

def gen (k : Gen) : Orbit.Generator := ⟨k.val,by omega⟩
def act (k : Gen) := Orbit.act (gen k)
def transform (w : List Gen) (s : State) := w.foldr act s
def Small (s : State) := ∀ j, s j < 60

set_option maxHeartbeats 5000000

private theorem keeps (k : Gen) : exchange (gen k) false = false :=
  (by decide +kernel : ∀ k, exchange (gen k) false = false) k

private theorem bounded {s : State} (hs : Small s) (k : Gen) : Small (act k s) :=
  fun j => (by decide +kernel : ∀ g (i : Site), Orbit.col g i.val < 60)
    (gen k) ⟨_,hs _⟩

private def back (k : Gen) (s : State) :=
  if k.val = 0 ∨ k.val = 2 then act k (act k s) else act k s

private theorem cancel {s : State} (hs : Small s) (k : Gen) : act k (back k s) = s := by
  have hp : ∀ g : Gen, ∀ i, if g.val = 0 ∨ g.val = 2 then
      Orbit.pos (gen g) (Orbit.pos (gen g) (Orbit.pos (gen g) i)) = i
      else Orbit.pos (gen g) (Orbit.pos (gen g) i) = i := by decide +kernel
  have hc : ∀ g : Gen, ∀ i : Site, if g.val = 0 ∨ g.val = 2 then
      Orbit.col (gen g) (Orbit.col (gen g) (Orbit.col (gen g) i.val)) = i.val
      else Orbit.col (gen g) (Orbit.col (gen g) i.val) = i.val := by decide +kernel
  funext i
  have p := hp k i
  have c := hc k ⟨_,hs i⟩
  unfold back
  split <;> rename_i e <;> simp only [e, ↓reduceIte] at p c <;>
    unfold act Orbit.act <;> rw [p] <;> exact c

private theorem reverseTrace {u s : State} (hs : Small s) (w : List Gen)
    (h : Trace u false (transform w s)) : Trace u false s := by
  have action {v} (k : Gen) (a : Trace u false v) : Trace u false (act k v) := by
    have t := Trace.frame (gen k) a
    rw [keeps] at t
    exact t
  have bound (v : List Gen) : Small (transform v s) := by
    induction v with
    | nil => exact hs
    | cons k _ ih => exact bounded ih k
  induction w with
  | nil => exact h
  | cons k w ih =>
    apply ih
    have eq : back k (act k (transform w s)) = transform w s := by
      have := cancel (bound w) k
      unfold back at *
      split <;> split at this <;> first | exact this | contradiction
    rw [← eq]
    unfold back
    split
    · exact action k (action k h)
    · exact action k h

/-- The four offsets are independent. Only the 12 edge sites are read. -/
def Match (u s : State) :=
  ∃ d : Shifts, ∀ j, edge j → ∀ f i,
    u j = (piece false f i).val ↔ s j = (piece false f (i + d f)).val

theorem Match.trans {u s t} (h : Match u s) (a : Match s t) : Match u t := by
  obtain ⟨d,hd⟩ := h
  obtain ⟨e,he⟩ := a
  refine ⟨fun f => d f + e f,fun j hj f i => ?_⟩
  rw [← Algebra.tri_assoc]
  exact (hd j hj f i).trans (he j hj f _)

theorem Match.frame {u s} (h : Match u s) (k : Gen) : Match (act k u) (act k s) := by
  let v : State := fun j => if edge j then u j else s j
  have hv : Same false v s := by
    obtain ⟨d,hd⟩ := h
    have disjoint : ∀ j, centre false j → ¬edge j := by decide +kernel
    exact ⟨fun j hj => ite_eq_right (disjoint j hj),d,fun j hj => by simp only [v,hj,↓reduceIte]; exact hd j hj⟩
  have moved := RawOrbit.mapSame (gen k) hv
  rw [keeps] at moved
  obtain ⟨d,hd⟩ := moved.2
  refine ⟨d,fun j hj => ?_⟩
  have eq : act k u j = act k v j :=
    congrArg (Orbit.col (gen k)) (ite_eq_left ((frames (gen k) false j).1.mpr hj)).symm
  rw [eq]
  exact hd j hj

/-- The only edge comparisons needed are the solved arrangement, five
generators, and two moves. None reads the centre table. -/
structure EdgeChecks (e : E → State) : Prop where
  start : ∃ i, Match (e i) solved
  frame : ∀ i k, ∃ j, Match (e j) (act k (e i))
  turn : ∀ i m, m = 0 ∨ m = 3 → ∃ j, Match (e j) (step (e i) m)

variable {e : E → State}
def Valid (e : E → State) (s : State) := ∃ i, Match (e i) s

theorem Valid.frame (check : EdgeChecks e) {s} (h : Valid e s) (k : Gen) :
    Valid e (act k s) := by
  obtain ⟨i,hi⟩ := h
  obtain ⟨j,hj⟩ := check.frame i k
  exact ⟨j,hj.trans (hi.frame k)⟩

theorem Valid.transform (check : EdgeChecks e) {s} (h : Valid e s) (w : List Gen) :
    Valid e (ProductGraph.transform w s) := by
  induction w with
  | nil => exact h
  | cons k _ ih => exact ih.frame check k

private def Preserves (e : E → State) (m : Move) :=
  ∀ s, Small s → Valid e s → Valid e (step s m)

private theorem conjugate (check : EdgeChecks e) (k : Gen) {m} (h : Preserves e m) :
    Preserves e (Orbit.mv (gen k) m) := by
  intro s hs hv
  have pre : Small (back k s) ∧ Valid e (back k s) := by
    unfold back
    split
    · exact ⟨bounded (bounded hs k) k, (hv.frame check k).frame check k⟩
    · exact ⟨bounded hs k,hv.frame check k⟩
  have a := (h _ pre.1 pre.2).frame check k
  have eq : act k (step (back k s) m) = step (act k (back k s)) (Orbit.mv (gen k) m) :=
    Orbit.equiv _ _ [m]
  rwa [eq,cancel hs] at a

theorem Valid.turn (check : EdgeChecks e) {s} (hs : Small s) (hv : Valid e s) (m : Move) :
    Valid e (step s m) := by
  have base (n : Move) (hn : n = 0 ∨ n = 3) : Preserves e n := by
    rintro t _ ⟨i,d,hd⟩
    obtain ⟨j,hj⟩ := check.turn i n hn
    exact ⟨j,hj.trans ⟨d,fun l hl => hd _ ((stable false n l).1 hl)⟩⟩
  let routes : List (Move × List Gen) := [
    (0,[]),(0,[1]),(0,[0,1]),(3,[]),(3,[1]),(0,[0]),(3,[1,0]),(3,[1,0,0]),
    (0,[1,4]),(0,[4]),(0,[0,1,4]),(3,[4]),(3,[1,4]),(0,[0,4]),(3,[1,4,0]),(3,[1,0,4])]
  have reach : ∀ m : Move, let row := routes.getD m.val (0,[])
                           (row.1 = 0 ∨ row.1 = 3) ∧
                           row.2.foldl (fun a k => Orbit.mv (gen k) a) row.1 = m := by
    unfold routes
    decide +kernel
  have extend (w : List Gen) (n : Move) (start : Preserves e n) :
      Preserves e (w.foldl (fun a k => Orbit.mv (gen k) a) n) := by
    induction w generalizing n with
    | nil => exact start
    | cons k _ ih => exact ih _ (conjugate check k start)
  have h := reach m
  exact (h.2 ▸ extend (routes.getD m.val (0,[])).2 _ (base _ h.1) : Preserves e m) s hs hv

def pack (c : C) (i : E) : Slot := ⟨2956800*c.val + i.val, by omega⟩
def row (q : Slot) : C := ⟨q.val / 2956800, by omega⟩
def col (q : Slot) : E := ⟨q.val % 2956800, by omega⟩

def combine (a z : State) : State := fun j => if edge j then z j else a j

def graph (a : C → State) (e : E → State) (rank : Slot → Fin 12) : Graph :=
  ⟨fun q => combine (a (row q)) (e (col q)), rank⟩

variable {a : C → State} {rank : Slot → Fin 12}

theorem atPair (a : C → State) (e : E → State) (rank : Slot → Fin 12) (c : C) (i : E) :
    (graph a e rank).rep (pack c i) = combine (a c) (e i) := by
  have r : row (pack c i) = c := Fin.ext (by unfold row pack; simp only; omega)
  have l : col (pack c i) = i := Fin.ext (by unfold col pack; simp only; omega)
  simp only [graph,r,l]

private theorem centres (a z : State) : sameCentre false a (combine a z) := by
  have disjoint : ∀ j, centre false j → ¬edge j := by decide +kernel
  exact fun j hj => (ite_eq_right (disjoint j hj)).symm

private theorem moveCentres {s t} (h : sameCentre false s t) (w : List Gen) :
    sameCentre false (transform w s) (transform w t) := by
  induction w with
  | nil => exact h
  | cons k _ ih =>
    exact fun j hj => congrArg (Orbit.col (gen k))
      (ih _ ((frames (gen k) false j).2.mpr (by rw [keeps]; exact hj)))

/-- One word per centre transition, in the normalizing direction.
The same five generators are used for both coordinates. -/
structure CentreChecks (a : C → State) : Prop where
  start : ∃ c w, sameCentre false (a c) (transform w solved)
  turn : ∀ c m, ∃ d w, sameCentre false (a d) (transform w (step (a c) m))

private theorem assemble (rank : Slot → Fin 12) {s : State} (hs : Small s)
    (valid : Valid e s) (check : EdgeChecks e) {c : C} {w : List Gen}
    (hc : sameCentre false (a c) (transform w s)) :
    ∃ r, Trace ((graph a e rank).rep r) false s := by
  obtain ⟨i,d,hd⟩ := valid.transform check w
  refine ⟨pack c i,reverseTrace hs w ?_⟩
  rw [atPair]
  refine .raw .start ⟨fun j hj => ((centres (a c) (e i)) j hj).symm.trans (hc j hj),
    d,fun j hj => ?_⟩
  simp only [combine,hj,↓reduceIte]
  exact hd j hj

theorem stepOK (rank : Slot → Fin 12) (ca : CentreChecks a) (ce : EdgeChecks e)
    (ha : ∀ c, Small (a c)) (he : ∀ i, Small (e i)) (q : Slot) (m : Move) :
    ∃ r, Trace ((graph a e rank).rep r) false (step ((graph a e rank).rep q) m) := by
  let s := (graph a e rank).rep q
  have hs : Small s := by
    intro j
    unfold s graph combine
    simp only
    split
    · exact he _ _
    · exact ha _ _
  have hv : Valid e s := by
    refine ⟨col q,fun _ => 0,fun j hj f i => ?_⟩
    simp only [s,graph,combine,hj,↓reduceIte,Fin.add_zero]
  obtain ⟨c,w,hc⟩ := ca.turn (row q) m
  have h : sameCentre false (step (a (row q)) m) (step s m) :=
    fun j hj => centres _ _ _ ((stable false m j).2 hj)
  exact assemble rank (fun _ => hs _) (hv.turn ce hs m) ce (c := c) (w := w)
    (fun j hj => (hc j hj).trans (moveCentres h w j hj))

theorem checked (ca : CentreChecks a) (ce : EdgeChecks e)
    (ha : ∀ c, Small (a c)) (he : ∀ i, Small (e i))
    (eleven : ∀ q, (rank q).val = 11 → ∃ u, Join.J11.index.first u ∧
      Trace u false ((graph a e rank).rep q)) : Checked (graph a e rank) := by
  obtain ⟨c,w,hc⟩ := ca.start
  have small : Small solved := by unfold Small; decide +kernel
  exact ⟨assemble rank small ce.start ce (a := a) (c := c) (w := w) hc,
    stepOK rank ca ce ha he,eleven⟩

end Fto.Physical.ProductGraph
