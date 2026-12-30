import Fto.MultiAnchor
import Fto.FastAnchorTables

namespace Fto.Physical.KeyBatch.FastAnchor
open Sliced Algebra Coverage TwoAnchor MultiAnchor
set_option maxHeartbeats 4000000
set_option maxRecDepth 8192

/-- Label one copy of each tip and each cyclic edge ring. -/
def labels (j : Nat) :=
  (0xba9876000543210000000000222211001100000000000000000000000000 >>> (4*j)) % 16

private theorem tip : ∀ j, labels (tipSite 2 j).val = j.val := by decide +kernel
private theorem ring : ∀ f j, labels (ringSite 0 f j).val = j.val := by decide +kernel

def inverseColumn (n x : Nat) : List Shift → Nat
  | [] => ones n * (move (undo 0)).val
  | m :: ms => choose (ones n * (move (undo m)).val) (inverseColumn n x ms) (Sliced.mask n x m.val)

private theorem readInverse {n i} (hi : i < n) (x : Nat) (ms : List Shift) :
    byte (inverseColumn n x ms) i = (move (undo (pick (byte x i) ms))).val := by
  induction ms with
  | nil => exact byte_repeat hi (by decide)
  | cons m ms ih =>
    rw [inverseColumn, byte_choose hi (by omega),byte_repeat hi (by omega),ih,pick]
    split <;> rfl

def rewind (n : Nat) (xs : List Nat) : Rows :=
  xs.foldr (fun x s => Sliced.turn n s
    (inverseColumn n (x &&& (ones n * 15)) (List.finRange 8))) (fun j => ones n * labels j)

private theorem rewind_eq {n i} (hi : i < n) (xs : List Nat) :
    lane (rewind n xs) i = run (fun j => labels j.val) (turns (back (word i xs))) := by
  induction xs with
  | nil =>
    funext j
    exact byte_repeat hi (show labels j.val < 256 from Nat.lt_trans (Nat.mod_lt _ (by decide : 0 < 16)) (by decide))
  | cons x xs ih =>
    unfold rewind at *
    rw [List.foldr_cons, Sliced.advance hi, readInverse hi, byte_and, byte_repeat hi (by decide),
      ite_eq_left (move _).isLt, ih]
    have eq (m : Move) : Fin.ofNat 16 m.val = m := Fin.ext (Nat.mod_eq_of_lt m.isLt)
    rw [eq]
    unfold word turns
    rw [List.map_cons,back,List.map_append,run_append]
    rfl

def result (t : Pack) (a : Anchor) : Rows :=
  a.pairs.foldl (advanceA t.main.count) (rewind t.main.count t.main.pairs)

private theorem result_eq (t : Pack) (a : Anchor) (i : Fin t.main.count) :
    lane (result t a) i.val = run (fun j => labels j.val) (turns (t.delta i.val a)) := by
  rw [result, ← replay i.isLt, rewind_eq i.isLt, Pack.delta]
  unfold turns
  rw [List.map_append, run_append]

def corners (s : Rows) (i : Nat) (j : Tip) : Tip :=
  Fin.ofNat 12 (byte (s (tipSite 2 j).val) i)

def edges (s : Rows) (i : Nat) (f : Fin 4) : Fin 3 :=
  Fin.ofNat 3 (byte (s (ringSite 0 f 0).val) i)

def key (i : Shell.Index) := Fin.ofNat 335 (code i % 512)
def idx (i : Shell.Index) := Fin.ofNat 24 ((code i >>> 9) % 32)
def swap (i : Shell.Index) := (code i).testBit 14

def route (i : Shell.Index) : PairOrbit.Route 2489 Tip :=
  ⟨Shell.perm (NineBuckets.rep (key i)),applyWord (NineMotion.word (idx i)),
    (NineMotion.symmetry (idx i)).sym,swap i⟩

def transport (i : Shell.Index) := NineMotion.pull (NineMotion.symmetry (idx i)) (swap i)

private theorem key_eq : key = NineRoutes.key := by
  funext i
  rw [key,code_eq]
  rfl

private theorem route_eq : route = NineRoutes.route := by
  funext i
  simp only [route,applyWord_eq,key_eq,idx,swap,code_eq]
  rfl

private theorem transport_eq : transport = NineRoutes.transport := by
  funext i
  simp only [transport,idx,swap,code_eq]
  rfl

def marks (s : Rows) (i : Nat) :=
  bits (SmallNine.lookup NineBuckets.b key route transport
    (Fin.ofNat 11520 (NineIndex.decode (corners s i))) (edges s i))

theorem marks_eq (t : Pack) (a : Anchor) (i : Fin t.main.count) :
    marks (result t a) i.val = MultiAnchor.mask (t.delta i.val a) := by
  have hc : corners (result t a) i.val = cWord (t.delta i.val a) := by
    funext j
    change Fin.ofNat 12 (lane (result t a) i.val (tipSite 2 j)) = _
    rw [result_eq,turns,tips,tip]
    exact Fin.ext (Nat.mod_eq_of_lt (Fin.isLt _))
  have he : edges (result t a) i.val = offset (eWord (t.delta i.val a)) := by
    funext f
    change Fin.ofNat 3 (lane (result t a) i.val (ringSite 0 f 0)) = _
    rw [result_eq,turns,rings,ring,Fin.zero_add]
    exact Fin.ext (Nat.mod_eq_of_lt (Fin.isLt _))
  rw [marks,hc,he,key_eq,route_eq,transport_eq]
  rfl

def check (t : Pack) (i : Nat) :=
  (t.extra.foldl (fun m a => m &&& marks (result t a) i)
    (marks (result t t.second) i)) == 0

theorem check_eq (t : Pack) (i : Fin t.main.count) : check t i.val = t.check i.val := by
  have eq : (fun m a => m &&& marks (result t a) i.val) =
      (fun m a => m &&& MultiAnchor.mask (t.delta i.val a)) := by
    funext m a
    rw [marks_eq]
  rw [check,eq,marks_eq,Pack.check,intersection,List.foldl_map]

abbrev routes (t : Pack) (start count : Nat) :=
  (List.range' start count).all (check t) = true

theorem join {t : Pack} (s m n : Nat) (a : routes t s m) (b : routes t (s+m) n) :
    routes t s (m+n) := by
  unfold routes at *
  rw [← List.range'_append, List.all_append, Nat.one_mul, a, b]
  rfl

theorem verified {t : Pack} (a : t.main.goodAt 13 = true) (b : t.anchors = true)
    (r : (List.range t.main.count).all (check t) = true) : t.ok = true := by
  rw [Pack.ok,a,b]
  apply List.all_eq_true.mpr
  intro i hi
  exact (check_eq t ⟨i,List.mem_range.mp hi⟩) ▸ List.all_eq_true.mp r i hi

theorem verifiedRoutes {t : Pack} (a : t.main.goodAt 13 = true) (b : t.anchors = true)
    (r : routes t 0 t.main.count) : t.ok = true :=
  verified a b (by rw [List.range_eq_range']; exact r)

end Fto.Physical.KeyBatch.FastAnchor
