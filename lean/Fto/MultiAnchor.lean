import Fto.TwoAnchor

namespace Fto.Physical.KeyBatch.MultiAnchor
open Algebra Coverage TwoAnchor NineMotion
set_option maxHeartbeats 5000000
set_option maxRecDepth 8192

/-- Strictly ordered coordinates let all anchors use the same bit numbering. -/
private def rank (n : Nat) :=
  let p := NineIndex.coord (Fin.ofNat 2489 n)
  p.1.val * 81 + p.2.val

private theorem adjacent :
    (List.range 2488).all (fun n => decide (rank n < rank (n+1))) = true := by
  decide +kernel

private theorem increasing (i j : Nat) (h : i < j) (hj : j < 2489) : rank i < rank j := by
  have a := of_decide_eq_true (List.all_eq_true.mp adjacent (j-1)
    (List.mem_range.mpr (by omega)))
  rw [show j-1+1 = j by omega] at a
  by_cases eq : i = j-1
  · exact eq.symm ▸ a
  exact Nat.lt_trans (increasing i (j-1) (by omega) (by omega)) a
termination_by j

private theorem injective : Function.Injective NineIndex.coord := by
  intro i j eq
  have e : rank i.val = rank j.val := by
    unfold rank
    rw [show Fin.ofNat 2489 i.val = i from Fin.ext (Nat.mod_eq_of_lt i.isLt),
        show Fin.ofNat 2489 j.val = j from Fin.ext (Nat.mod_eq_of_lt j.isLt), eq]
  apply Fin.ext
  rcases Nat.lt_trichotomy i.val j.val with lt|same|gt
  · exact False.elim (Nat.ne_of_lt (increasing _ _ lt j.isLt) e)
  · exact same
  · exact False.elim (Nat.ne_of_lt (increasing _ _ gt i.isLt) e.symm)

abbrev Entries := List (PairOrbit.Entry 2489)

def bits : Entries → Nat
  | [] => 0
  | x :: xs => (1 <<< x.1.val) ||| bits xs

private theorem marked {x : PairOrbit.Entry 2489} {xs : Entries} (hx : x ∈ xs) :
    (bits xs).testBit x.1.val = true := by
  induction xs with
  | nil => cases hx
  | cons y ys ih =>
    rw [bits,Nat.testBit_or,Bool.or_eq_true]
    rcases List.mem_cons.mp hx with rfl|hy
    · left
      simp [Nat.testBit_shiftLeft]
    exact Or.inr (ih hy)

def rows (d : Block) : Entries :=
  SmallNine.lookup NineBuckets.b NineRoutes.key NineRoutes.route NineRoutes.transport
    (NineTest.index d) (offset (eWord d))

def mask (d : Block) := bits (rows d)

private theorem markedAt (db : NineTest.Complete NineRoutes.db)
    {s : State} {d w : Block} (hd : within (run s (turns d)) 13)
    (bad : ¬within (run s (turns w)) 22) {u : Point}
    (hp : NineIndex.coord u ∈ Thin9.tails)
    (pc : cWord w = Shell.perm (NineIndex.coord u).1)
    (pe : eWord w = (NineIndex.coord u).2) : (mask d).testBit u.val = true := by
  obtain ⟨q,hq,rel,he⟩ := PairNine.otherTail hd bad (p := NineIndex.coord u) pc pe
  rw [← NineTest.index_ok d] at rel
  have mem := db _ _ hp _ hq rel
  rw [he] at mem
  change NineIndex.coord u ∈ (rows d).map (fun x => NineIndex.coord x.1) at mem
  obtain ⟨x,hx,h⟩ := List.mem_map.mp mem
  rw [← injective h]
  exact marked hx

def intersection (d : Block) (ds : List Block) :=
  ds.foldl (fun m a => m &&& mask a) (mask d)

private theorem remains (i m : Nat) (ds : List Block) (start : m.testBit i = true)
    (h : ∀ a ∈ ds, (mask a).testBit i = true) :
    (ds.foldl (fun m a => m &&& mask a) m).testBit i = true := by
  induction ds generalizing m with
  | nil => exact start
  | cons a ds ih =>
    rw [List.foldl_cons]
    apply ih
    · rw [Nat.testBit_and,start,h a (by simp)]
      rfl
    exact fun b hb => h b (by simp [hb])

theorem finish (db : NineTest.Complete NineRoutes.db) {s : State}
    (hs : within s 13) {d : Block} {ds : List Block}
    (anchors : ∀ a ∈ d :: ds, within (run s (turns a)) 13)
    (checked : intersection d ds = 0) (w : Block) :
    within (run s (turns w)) 22 := by
  apply Classical.byContradiction
  intro bad
  obtain ⟨p,hp,pc,pe⟩ := PairNine.tail hs w bad
  obtain ⟨u,rfl⟩ := NineIndex.covers p hp
  have h := fun a ha => markedAt db (anchors a ha) bad hp pc pe
  have bit : (intersection d ds).testBit u.val = true :=
    remains _ _ ds (h d (by simp)) (fun a ha => h a (by simp [ha]))
  simp [checked] at bit

/-- Each alternate page inherits the main keys. Group by anchor count to
avoid repeating anchors in lanes which close earlier. -/
structure Anchor where
  frames : Nat
  pairs : List Nat

structure Pack where
  main : Page
  second : Anchor
  extra : List Anchor

namespace Pack

def page (t : Pack) (a : Anchor) : Page :=
  {t.main with frames := a.frames, pairs := a.pairs}

def delta (t : Pack) (i : Nat) (a : Anchor) :=
  back (word i t.main.pairs) ++ word i a.pairs

def check (t : Pack) (i : Nat) :=
  intersection (t.delta i t.second) (t.extra.map (t.delta i)) == 0

abbrev routes (t : Pack) (start count : Nat) :=
  (List.range' start count).all t.check = true

theorem join {t : Pack} (s m n : Nat) (a : t.routes s m) (b : t.routes (s+m) n) :
    t.routes s (m+n) := by
  unfold routes at *
  rw [← List.range'_append, List.all_append, Nat.one_mul, a, b]
  rfl

def anchors (t : Pack) :=
  (t.second :: t.extra).all fun a => (t.page a).goodAt 13

def ok (t : Pack) := t.main.goodAt 13 && t.anchors &&
  (List.range t.main.count).all t.check

theorem verified {t : Pack} (a : t.main.goodAt 13 = true)
    (b : t.anchors = true) (r : t.routes 0 t.main.count) : t.ok = true := by
  rw [ok,a,b,List.range_eq_range']
  exact r

theorem sound (db : NineTest.Complete NineRoutes.db) {t : Pack} (h : t.ok = true)
    (i : Fin t.main.count) (w : Block) :
    within (run (keyState t.main.ring (t.main.key i)) (turns w)) 22 := by
  simp only [ok,Bool.and_eq_true] at h
  have hc := List.all_eq_true.mp h.2 i.val (List.mem_range.mpr i.isLt)
  unfold check at hc
  have out := finish db (TwoAnchor.anchored t.main h.1.1 i) (by
    intro a ha
    change a ∈ (t.second :: t.extra).map (t.delta i.val) at ha
    obtain ⟨b,hb,rfl⟩ := List.mem_map.mp ha
    simp only [delta,turns,List.map_append,run_append,run_back]
    exact TwoAnchor.anchored (t.page b) (List.all_eq_true.mp h.1.2 b hb) i)
    (beq_iff_eq.mp hc) (back (word i.val t.main.pairs) ++ w)
  simp only [turns,List.map_append,run_append,run_back] at out
  exact out

end Pack

theorem allShifts (db : NineTest.Complete NineRoutes.db) {ts : List Pack}
    (ok : ts.all Pack.ok = true) {x : Entry}
    (h : x ∈ (ts.map Pack.main).flatMap Page.entries) (w : Block) :
    within (run (keyState x.1 x.2) (turns w)) 22 := by
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
  obtain ⟨t,ht,rfl⟩ := List.mem_map.mp hp
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact Pack.sound db (List.all_eq_true.mp ok t ht) i w

end Fto.Physical.KeyBatch.MultiAnchor
