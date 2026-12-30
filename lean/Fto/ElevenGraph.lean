import Fto.ProductGraph

namespace Fto.Physical.ProductGraph.Eleven
open Projection SingleSide Join.J11
set_option maxHeartbeats 5000000

-- Witnesses from upper/eleven_graph.{rs,py}. Only the 24 sites read by
-- Same false are specified. All byte strings are little endian.
def centres (x : Nat) : State := fun j =>
  (x >>> (8 * (if j.val < 45 then j.val - 36 else j.val - 42))) % 256

def edges (x : Nat) : State := fun j => (x >>> (8 * (j.val - 24))) % 256

def a0 := centres 0x242629262425292524252926
def a1 := centres 0x242926262524292425252629
def e0 := edges 0x23211a1d201c1f18191e1b22
def e1 := edges 0x1d1a2123201c1f18191e1b22
def e2 := edges 0x191f20221b1d231e18211c1a

private theorem witness (r : Join.Row) (hr : r ∈ index.reps) (w : List Gen)
    (d : Shifts) (s : State)
    (hc : ∀ j, centre false j → transform w (readSite r.raw) j = s j)
    (he : ∀ j, edge j → ∀ f i,
      transform w (readSite r.raw) j = (piece false f i).val ↔
      s j = (piece false f (i + d f)).val) : Listed false s := by
  refine ⟨_,⟨r,hr,rfl⟩,.raw (v := transform w (readSite r.raw)) ?_ ⟨hc,d,he⟩⟩
  clear hc he
  induction w with
  | nil => exact .start
  | cons k w ih =>
    have h := Trace.frame (gen k) ih
    rw [(by decide +kernel : ∀ g : Gen, exchange (gen g) false = false) k] at h
    exact h

theorem firstSlot : Listed false (combine a0 e0) := by
  refine witness row28 (List.getElem_mem (l := rows) (n := 28) (by decide))
    [2,0,0] (fun f => if f = 2 then 2 else 0) _ ?_ ?_ <;> decide +kernel

theorem secondSlot : Listed false (combine a1 e1) := by
  refine witness row33 (List.getElem_mem (l := rows) (n := 33) (by decide))
    [4,1] (fun f => if f < 2 then Fin.ofNat 3 f.val else 2) _ ?_ ?_ <;> decide +kernel

theorem thirdSlot : Listed false (combine a1 e2) := by
  refine witness row40 (List.getElem_mem (l := rows) (n := 40) (by decide))
    [2,4,1] (fun f => if f < 2 then 1 else 2) _ ?_ ?_ <;> decide +kernel

variable {a : C → State} {e : E → State} {rank : Slot → Fin 12}

private theorem replace {u v : State} {c : C} {i : E}
    (h : Listed false (combine u v))
    (hc : sameCentre false u (a c)) (he : Match v (e i)) :
    Listed false ((graph a e rank).rep (pack c i)) := by
  rw [atPair]
  obtain ⟨s,hs,t⟩ := h
  obtain ⟨d,hd⟩ := he
  refine ⟨s,hs,.raw t ⟨fun j hj => ?_,d,fun j hj => ?_⟩⟩
  · have hn := (by decide +kernel : ∀ j, centre false j → ¬edge j) j hj
    simpa only [combine,hn,↓reduceIte] using hc j hj
  · simpa only [combine,hj,↓reduceIte] using hd j hj

theorem eleven
    (slots : ∀ q, (rank q).val = 11 →
      q = 4121835715 ∨ q = 4124943795 ∨ q = 4127405819)
    (ca : sameCentre false a0 (a 1394)) (cb : sameCentre false a1 (a 1395))
    (ea : Match e0 (e 56515)) (eb : Match e1 (e 207795)) (ec : Match e2 (e 2669819)) :
    ∀ q, (rank q).val = 11 → ∃ u, index.first u ∧ Trace u false ((graph a e rank).rep q) := by
  intro q h
  rcases slots q h with rfl | rfl | rfl
  · exact replace (rank := rank) firstSlot ca ea
  · exact replace (rank := rank) secondSlot cb eb
  · exact replace (rank := rank) thirdSlot cb ec

end Fto.Physical.ProductGraph.Eleven
