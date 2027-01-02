import Fto.Lower.GlobalCheckerOrbit
import Fto.Lower.GlobalCheckerFaceVolume

/-! The edge geometry underlying the index-12 face subgroups. -/
namespace Fto.Lower.GlobalCheckerFaceCosets
open Fto Fto.Lower.GlobalCheckerOrbit
set_option maxHeartbeats 2000000000

def edge (i : Fin 12) : Site := Fin.ofNat 60 (24 + i.val)

theorem frameRegular : ∀ i j : Fin 12, ∃ r : Fin 12,
    rot r (edge i) = edge j ∧
    ∀ s : Fin 12, rot s (edge i) = edge j → s = r := by decide +kernel

theorem solvedEdgesDistinct : ∀ i j : Fin 12,
    solved (edge i) = solved (edge j) → i = j := by decide +kernel

def edgeMove (m : Move) (i : Fin 12) : Fin 12 :=
  Fin.ofNat 12 ((src m (edge i)).val - 24)
def edgeFrame (r i : Fin 12) : Fin 12 :=
  Fin.ofNat 12 ((rot r (edge i)).val - 24)

theorem moveEdge : ∀ m i, src m (edge i) = edge (edgeMove m i) := by
  decide +kernel
theorem frameEdge : ∀ r i, rot r (edge i) = edge (edgeFrame r i) := by
  decide +kernel
theorem moveEdgeUndo : ∀ m i, edgeMove m (edgeMove (inverse m) i) = i ∧
    edgeMove (inverse m) (edgeMove m i) = i := by decide +kernel
theorem frameSeparate : ∀ r t i : Fin 12, edgeFrame r i = edgeFrame t i → r = t := by
  decide +kernel

-- Each legal state has distinct edges and contains every solved edge label.
def edgeLabels (s : State) : Prop :=
  (∀ i j : Fin 12, s (edge i) = s (edge j) → i = j) ∧
  (∀ i : Fin 12, ∃ j : Fin 12, s (edge j) = solved (edge i))

theorem edgeLabelsStep {s : State} (h : edgeLabels s) (m : Move) :
    edgeLabels (step s m) := by
  constructor
  · intro i j e
    have e' : s (edge (edgeMove m i)) = s (edge (edgeMove m j)) := by
      simpa only [step, moveEdge] using e
    have f := congrArg (edgeMove (inverse m)) (h.1 _ _ e')
    simpa only [(moveEdgeUndo m _).2] using f
  · intro i
    obtain ⟨j,hj⟩ := h.2 i
    refine ⟨edgeMove (inverse m) j, ?_⟩
    simpa only [step, moveEdge, (moveEdgeUndo m _).1] using hj

theorem legalEdgeLabels {s : State} (h : legal s) : edgeLabels s := by
  obtain ⟨w,rfl⟩ := h
  have hs : edgeLabels solved := ⟨solvedEdgesDistinct, fun i => ⟨i,rfl⟩⟩
  have aux : ∀ (v : List Move) (t : State), edgeLabels t → edgeLabels (run t v) := by
    intro v
    induction v with
    | nil => exact fun _ ht => ht
    | cons m v ih => exact fun t ht => ih _ (edgeLabelsStep ht m)
  exact aux w solved hs

-- A unique free frame puts any chosen labelled edge at its home site.
theorem uniqueEdgeFrame {s : State} (hs : edgeLabels s) (i : Fin 12) :
    ∃ r : Fin 12, rotate r s (edge i) = solved (edge i) ∧
      ∀ t : Fin 12, rotate t s (edge i) = solved (edge i) → t = r := by
  obtain ⟨j,hj⟩ := hs.2 i
  obtain ⟨r,hr,_⟩ := frameRegular i j
  refine ⟨r, ?_, ?_⟩
  · exact (congrArg s hr).trans hj
  · intro t ht
    apply frameSeparate t r i
    apply hs.1
    have hr' : rotate r s (edge i) = solved (edge i) := (congrArg s hr).trans hj
    simpa only [rotate, Function.comp_apply, frameEdge] using ht.trans hr'.symm

-- The six faces of mask 95 are exactly the faces avoiding edge 6.
theorem fixed95 : ∀ m : Move,
    (src m (edge 6) = edge 6) ↔ (95 : Nat).testBit (m.val % 8) = true := by
  decide +kernel

-- Mask 61 omits one more face, but still fixes edge 4.
theorem fixed61 : ∀ m : Move,
    (src m (edge 4) = edge 4) ↔ (125 : Nat).testBit (m.val % 8) = true := by
  decide +kernel

theorem mask61Sub : ∀ m : Move, (61 : Nat).testBit (m.val % 8) = true →
    (125 : Nat).testBit (m.val % 8) = true := by decide +kernel

def walk (w : List Move) (i : Site) : Site := w.foldl (fun j m => src m j) i

-- Paths from edge 0 to each other edge under the indicated face subgroup.
-- The entry for the fixed edge is unused.
def path61 (i : Fin 12) : List Move := (match i.val with
  | 0 => [] | 1 => [4,8] | 2 => [2] | 3 => [4] | 4 => []
  | 5 => [4,0,3] | 6 => [4,0,3,5] | 7 => [4,0,11]
  | 8 => [10] | 9 => [12] | 10 => [4,0,3,13] | _ => [4,0]
  : List Nat).map (Fin.ofNat 16)

def path95 (i : Fin 12) : List Move := (match i.val with
  | 0 => [] | 1 => [2,14] | 2 => [2] | 3 => [4] | 4 => [12,1]
  | 5 => [4,0,3] | 6 => [] | 7 => [12,9] | 8 => [10]
  | 9 => [12] | 10 => [2,6] | _ => [4,0]
  : List Nat).map (Fin.ofNat 16)

theorem paths61 : ∀ i : Fin 12, i ≠ 4 →
    walk (path61 i) (edge 0) = edge i ∧
    ∀ m ∈ path61 i, (61 : Nat).testBit (m.val % 8) = true := by
  decide +kernel

theorem paths95 : ∀ i : Fin 12, i ≠ 6 →
    walk (path95 i) (edge 0) = edge i ∧
    ∀ m ∈ path95 i, (95 : Nat).testBit (m.val % 8) = true := by
  decide +kernel

theorem walkAppend (u v : List Move) (i : Site) :
    walk (u ++ v) i = walk v (walk u i) := List.foldl_append

theorem walkBack (w : List Move) (i : Site) :
    walk (w.reverse.map inverse) (walk w i) = i := by
  have undo : ∀ m j, src (inverse m) (src m j) = j := by decide +kernel
  induction w generalizing i with
  | nil => rfl
  | cons m w ih =>
    change walk ((m :: w).reverse.map inverse)
      (walk w (src m i)) = i
    rw [List.reverse_cons, List.map_append, walkAppend, ih]
    exact undo m i

-- Any two nonfixed edges can be joined using just the specified faces.
theorem transitive61 (i j : Fin 12) (hi : i ≠ 4) (hj : j ≠ 4) :
    ∃ w : List Move, walk w (edge i) = edge j ∧
      ∀ m ∈ w, (61 : Nat).testBit (m.val % 8) = true := by
  refine ⟨(path61 i).reverse.map inverse ++ path61 j, ?_, ?_⟩
  · rw [walkAppend, ← (paths61 i hi).1, walkBack, (paths61 j hj).1]
  · have invMask : ∀ m : Move, (inverse m).val % 8 = m.val % 8 := by
      decide +kernel
    intro m hm
    simp only [List.mem_append, List.mem_map, List.mem_reverse] at hm
    rcases hm with ⟨n,hn,rfl⟩ | hm
    · rw [invMask]; exact (paths61 i hi).2 n hn
    · exact (paths61 j hj).2 m hm

theorem transitive95 (i j : Fin 12) (hi : i ≠ 6) (hj : j ≠ 6) :
    ∃ w : List Move, walk w (edge i) = edge j ∧
      ∀ m ∈ w, (95 : Nat).testBit (m.val % 8) = true := by
  refine ⟨(path95 i).reverse.map inverse ++ path95 j, ?_, ?_⟩
  · rw [walkAppend, ← (paths95 i hi).1, walkBack, (paths95 j hj).1]
  · have invMask : ∀ m : Move, (inverse m).val % 8 = m.val % 8 := by
      decide +kernel
    intro m hm
    simp only [List.mem_append, List.mem_map, List.mem_reverse] at hm
    rcases hm with ⟨n,hn,rfl⟩ | hm
    · rw [invMask]; exact (paths95 i hi).2 n hn
    · exact (paths95 j hj).2 m hm

-- Reorient after each turn so the tracked edge is again at home.
theorem homeFrameExists (k : Fin 12) (m : Move) :
    ∃ r : Fin 12, src m (rot r (edge k)) = edge k := by
  obtain ⟨r,hr,_⟩ := frameRegular k (edgeMove (inverse m) k)
  exact ⟨r, by rw [hr, moveEdge, (moveEdgeUndo m k).1]⟩

noncomputable def homeFrame (k : Fin 12) (m : Move) : Fin 12 :=
  (homeFrameExists k m).choose

noncomputable def normStep (k : Fin 12) (s : State) (m : Move) : State :=
  rotate (homeFrame k m) (step s m)

noncomputable def normRun (k : Fin 12) (s : State) (w : List Move) : State :=
  w.foldl (normStep k) s

theorem normHome (k : Fin 12) (s : State) (m : Move)
    (h : s (edge k) = solved (edge k)) :
    normStep k s m (edge k) = solved (edge k) := by
  exact (congrArg s (homeFrameExists k m).choose_spec).trans h

theorem normRunHome (k : Fin 12) (s : State) (w : List Move)
    (h : s (edge k) = solved (edge k)) :
    normRun k s w (edge k) = solved (edge k) := by
  induction w generalizing s with
  | nil => exact h
  | cons m w ih => exact ih _ (normHome k s m h)

theorem pullAll : ∀ (r : Fin 12) (m : Move), ∃ n : Move,
    ∀ i, rot r (src m i) = src n (rot r i) := by decide +kernel

theorem goalRotate {s : State} (r : Fin 12) (h : goal s) : goal (rotate r s) := by
  obtain ⟨t,ht⟩ := h
  change s = rotate t solved at ht
  obtain ⟨u,hu⟩ := rotateComp t r solved
  exact ⟨u, by change rotate r s = rotate u solved; rw [ht]; exact hu⟩

theorem goalUnrotate {s : State} (r : Fin 12) (h : goal (rotate r s)) : goal s := by
  obtain ⟨q,hq⟩ := rotInv r
  have h' := goalRotate q h
  rw [rotateInverse r q (fun i => (hq i).1)] at h'
  exact h'

-- A normalized scramble can be lifted to an ordinary scramble of the
-- same length, with one free rotation at the end.
theorem normToPhysical (k : Fin 12) (w : List Move) (r : Fin 12) (s : State) :
    ∃ (v : List Move) (t : Fin 12), v.length = w.length ∧
      normRun k (rotate r s) w = rotate t (run s v) := by
  induction w generalizing r s with
  | nil => exact ⟨[], r, rfl, rfl⟩
  | cons m w ih =>
    obtain ⟨n,hn⟩ := pullAll r m
    have h : step (rotate r s) m = rotate r (step s n) :=
      funext fun i => congrArg s (hn i)
    obtain ⟨q,hq⟩ := rotateComp r (homeFrame k m) (step s n)
    have h' : normStep k (rotate r s) m = rotate q (step s n) := by
      unfold normStep
      rw [h]
      exact hq
    obtain ⟨v,t,hv,ht⟩ := ih q (step s n)
    refine ⟨n :: v, t, by simpa using hv, ?_⟩
    change normRun k (normStep k (rotate r s) m) w = _
    rw [h']
    exact ht

-- Conversely, ordinary scrambles can be followed in the normalized
-- coordinates with the same length.
theorem physicalToNorm (k : Fin 12) (w : List Move) (r : Fin 12) (s : State) :
    ∃ (v : List Move) (t : Fin 12), v.length = w.length ∧
      normRun k (rotate r s) v = rotate t (run s w) := by
  induction w generalizing r s with
  | nil => exact ⟨[], r, rfl, rfl⟩
  | cons m w ih =>
    have h : step (rotate r s) (liftMove r m) = rotate r (step s m) :=
      funext fun i => congrArg s ((liftAll r m).choose_spec i).symm
    obtain ⟨q,hq⟩ := rotateComp r (homeFrame k (liftMove r m)) (step s m)
    have h' : normStep k (rotate r s) (liftMove r m) = rotate q (step s m) := by
      unfold normStep
      rw [h]
      exact hq
    obtain ⟨v,t,hv,ht⟩ := ih q (step s m)
    refine ⟨liftMove r m :: v, t, by simpa using hv, ?_⟩
    change normRun k (normStep k (rotate r s) (liftMove r m)) v = _
    rw [h']
    exact ht

def normWithin (k : Fin 12) (s : State) (n : Nat) : Prop :=
  ∃ w : List Move, w.length ≤ n ∧ goal (normRun k s w)

theorem normWithinIff (k : Fin 12) (s : State) (n : Nat) :
    normWithin k s n ↔ within s n := by
  have hz : rotate 0 s = s := funext fun i => congrArg s (rotZero i)
  constructor
  · rintro ⟨w,hw,hg⟩
    obtain ⟨v,t,hv,ht⟩ := normToPhysical k w 0 s
    rw [hz] at ht
    exact ⟨v, by omega, goalUnrotate t (ht ▸ hg)⟩
  · rintro ⟨w,hw,hg⟩
    obtain ⟨v,t,hv,ht⟩ := physicalToNorm k w 0 s
    rw [hz] at ht
    exact ⟨v, by omega, ht ▸ goalRotate t hg⟩

end Fto.Lower.GlobalCheckerFaceCosets
