import Fto.FastAnchor
import Fto.LongFamily

namespace Fto.Physical.KeyBatch.FourteenTail
open Algebra Sliced Coverage
set_option maxHeartbeats 5000000
set_option maxRecDepth 8192
attribute [local irreducible] Shell.page

section
open Shell Multi
variable {n : Nat}

private theorem trits (d w : List Shift) (i : Fin 4) :
    offset (eWord (d ++ w)) i - offset (eWord w) i = offset (eWord d) i := by
  induction d with
  | nil =>
    simp only [List.nil_append, eWord, offset_zero]
    exact (by decide : ∀ a : Fin 3, a - a = 0) _
  | cons m d ih =>
    rw [List.cons_append,eWord,eWord,offset_shift,offset_shift,← ih]
    exact (by decide : ∀ a b c : Fin 3, a + b - c = a - c + b) _ _ _

theorem tail {s : State} (hs : within s n) (w : List Shift)
    (bad : ¬within (run s (w.map move)) (n+9)) :
    ∃ p ∈ Thin9.tails, cWord w = perm p.1 ∧ eWord w = p.2 := by
  obtain ⟨c,hc⟩ := represented HA.valid w
  have h := Thin9.cert.2 c.val (Nat.zero_le _) c.isLt (eWord w)
  rw [show Fin.ofNat 11520 c.val = c from Fin.ext (Nat.mod_eq_of_lt c.isLt)] at h
  rcases h with hit | miss
  · apply False.elim
    apply bad
    apply via s hs w (k:=9)
    rw [← hc]
    exact witness HA.valid 9 (by decide) c _ hit
  exact ⟨_,miss,hc.symm,rfl⟩

variable {s : State} {d : List Shift}

private theorem cancelEdge (d w : List Shift) :
    eWord (d ++ (back d ++ w)) = eWord w := by
  induction d generalizing w with
  | nil => rfl
  | cons m d ih =>
    rw [back,List.append_assoc,List.cons_append,eWord,ih]
    exact unshift _ _

theorem otherTail (hd : within (run s (d.map move)) n)
    {w : List Shift} (bad : ¬within (run s (w.map move)) (n+9))
    {p : Coord} (pcw : cWord w = perm p.1) (pew : eWord w = p.2) :
    ∃ q ∈ Thin9.tails, perm p.1 = cWord d ∘ perm q.1 ∧
      (fun i => offset p.2 i - offset q.2 i) = offset (eWord d) := by
  let v := back d ++ w
  have eq : run s ((d ++ v).map move) = run s (w.map move) := by
    simp only [v,List.map_append,run_append,run_back]
  have pe : eWord (d ++ v) = p.2 := (cancelEdge d w).trans pew
  have pc : cWord (d ++ v) = perm p.1 := by
    rw [← pcw,c_append,show v = back d ++ w from rfl,c_append]
    exact funext fun i => c_back d (cWord w i)
  obtain ⟨q,hq,qc,qe⟩ := tail hd v (by
    rw [← run_append,← List.map_append,eq]
    exact bad)
  refine ⟨q,hq,?_,?_⟩
  · rw [← pc,c_append,qc]
  · rw [← pe,← qe]
    exact funext (trits d v)

end

variable {p : Page}

theorem anchor (ok : p.goodAt 14 = true) (i : Fin p.count) :
    within (Sparse.reference p i) 14 ∧
    ∃ v : Block, run (keyState p.ring (p.key i)) (turns v) = Sparse.reference p i := by
  simp only [Page.goodAt,Bool.and_eq_true,decide_eq_true_eq] at ok
  refine ⟨weaken (replayBound p.batch ok.2 i) ok.1,?_⟩
  rw [← p.beginAt]
  exact replayA i.isLt p.start p.pairs

theorem anyTail {p : Page} (ok : p.goodAt 14 = true) (i : Fin p.count) (a : Block)
    (bad : ¬ within (run (keyState p.ring (p.key i)) (turns a)) 23) :
    ∃ u ∈ Thin9.tails, Multi.AtShift (Sparse.reference p i) u
      (run (keyState p.ring (p.key i)) (turns a)) := by
  obtain ⟨small,v,hv⟩ := anchor ok i
  have align : run (Sparse.reference p i) (turns (back v ++ a)) =
      run (keyState p.ring (p.key i)) (turns a) := by
    rw [← hv,turns,turns,List.map_append,run_append,run_back]
    rfl
  rw [← align] at bad ⊢
  obtain ⟨u,hu,hc,he⟩ := tail small (back v ++ a) bad
  exact ⟨u,hu,Multi.realizes _ u (back v ++ a) hc he⟩

def Tails (ps : List Page) (paired : List Entry) : Prop :=
  ∀ p ∈ ps, ∀ i : Fin p.count, (p.ring,p.key i) ∉ paired →
    ∀ u ∈ Thin9.tails, ∀ t, Multi.AtShift (Sparse.reference p i) u t → within t 23

variable {ps : List Page} {paired : List Entry}

theorem tailBound (unique : (ps.flatMap Page.entries).Nodup)
    (sub : paired.Sublist (ps.flatMap Page.entries)) (ys : List Entry) (nd : ys.Nodup)
    (pending : ∀ y ∈ ys, y ∈ ps.flatMap Page.entries ∧ y ∉ paired) :
    ys.length * Thin9.tails.length ≤ ((ps.flatMap Page.entries).length - paired.length) * 2489 := by
  have distinct : (ys ++ paired).Nodup := by
    refine List.nodup_append.mpr ⟨nd,sub.nodup unique,?_⟩
    rintro x hx y hy rfl
    exact (pending x hx).2 hy
  have bound := distinct.length_le_of_subset (l₂ := ps.flatMap Page.entries) (by
    intro x hx
    rcases List.mem_append.mp hx with h | h
    · exact (pending x h).1
    exact sub.subset h)
  rw [List.length_append] at bound
  rw [Thin9.tailSize]
  omega

theorem listed (ok : ps.all (fun p => p.goodAt 14) = true)
    (solved : ∀ x ∈ paired, LongFamily.solves23 x)
    (tails : Tails ps paired) {x : Entry} (listed : x ∈ ps.flatMap Page.entries) :
    LongFamily.solves23 x := by
  by_cases done : x ∈ paired
  · exact solved x done
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp listed
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  intro a
  apply Classical.byContradiction
  intro bad
  obtain ⟨u,hu,shift⟩ := anyTail (List.all_eq_true.mp ok p hp) i a bad
  exact bad (tails p hp i done u hu _ shift)

open MultiAnchor TwoAnchor NineMotion
variable {n : Nat}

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

private theorem markedAt (db : NineTest.Complete NineRoutes.db)
    {s : State} {d w : Block} (hd : within (run s (turns d)) n)
    (bad : ¬within (run s (turns w)) (n+9)) {u : Point}
    (hp : NineIndex.coord u ∈ Thin9.tails)
    (pc : cWord w = Shell.perm (NineIndex.coord u).1)
    (pe : eWord w = (NineIndex.coord u).2) : (MultiAnchor.mask d).testBit u.val = true := by
  obtain ⟨q,hq,rel,he⟩ := otherTail hd bad (p := NineIndex.coord u) pc pe
  rw [← NineTest.index_ok d] at rel
  have mem := db _ _ hp _ hq rel
  rw [he] at mem
  change NineIndex.coord u ∈ (rows d).map (fun x => NineIndex.coord x.1) at mem
  obtain ⟨x,hx,h⟩ := List.mem_map.mp mem
  rw [← injective h]
  exact marked hx

private theorem remains (i m : Nat) (ds : List Block) (start : m.testBit i = true)
    (h : ∀ a ∈ ds, (MultiAnchor.mask a).testBit i = true) :
    (ds.foldl (fun m a => m &&& MultiAnchor.mask a) m).testBit i = true := by
  induction ds generalizing m with
  | nil => exact start
  | cons a ds ih =>
    rw [List.foldl_cons]
    apply ih
    · rw [Nat.testBit_and,start,h a (by simp)]
      rfl
    exact fun b hb => h b (by simp [hb])

theorem finish (db : NineTest.Complete NineRoutes.db) {s : State}
    (hs : within s n) {d : Block} {ds : List Block}
    (anchors : ∀ a ∈ d :: ds, within (run s (turns a)) n)
    (checked : intersection d ds = 0) (w : Block) :
    within (run s (turns w)) (n+9) := by
  apply Classical.byContradiction
  intro bad
  obtain ⟨p,hp,pc,pe⟩ := tail hs w bad
  obtain ⟨u,rfl⟩ := NineIndex.covers p hp
  have h := fun a ha => markedAt db (anchors a ha) bad hp pc pe
  have bit : (intersection d ds).testBit u.val = true :=
    remains _ _ ds (h d (by simp)) (fun a ha => h a (by simp [ha]))
  simp [checked] at bit

theorem anchored (p : Page) (h : p.goodAt n = true) (i : Fin p.count) :
    within (run (keyState p.ring (p.key i)) (turns (word i.val p.pairs))) n := by
  simp only [Page.goodAt,Bool.and_eq_true,decide_eq_true_eq] at h
  rw [← p.beginAt,replay i.isLt]
  exact weaken (replayBound p.batch h.2 i) h.1

def anchors (t : Pack) :=
  (t.second :: t.extra).all fun a => (t.page a).goodAt 14

def ok (t : Pack) := t.main.goodAt 14 && anchors t &&
  (List.range t.main.count).all t.check

theorem verified {t : Pack} (a : t.main.goodAt 14 = true) (b : anchors t = true)
    (r : (List.range t.main.count).all (FastAnchor.check t) = true) : ok t = true := by
  rw [ok,a,b]
  apply List.all_eq_true.mpr
  intro i hi
  exact (FastAnchor.check_eq t ⟨i,List.mem_range.mp hi⟩) ▸ List.all_eq_true.mp r i hi

theorem verifiedRoutes {t : Pack} (a : t.main.goodAt 14 = true) (b : anchors t = true)
    (r : FastAnchor.routes t 0 t.main.count) : ok t = true :=
  verified a b (by rw [List.range_eq_range']; exact r)

theorem sound (db : NineTest.Complete NineRoutes.db) {t : Pack} (h : ok t = true)
    (i : Fin t.main.count) (w : Block) :
    within (run (keyState t.main.ring (t.main.key i)) (turns w)) 23 := by
  simp only [ok,Bool.and_eq_true] at h
  have hc := List.all_eq_true.mp h.2 i.val (List.mem_range.mpr i.isLt)
  unfold Pack.check at hc
  have out := finish db (anchored t.main h.1.1 i) (by
    intro a ha
    change a ∈ (t.second :: t.extra).map (t.delta i.val) at ha
    obtain ⟨b,hb,rfl⟩ := List.mem_map.mp ha
    simp only [Pack.delta,turns,List.map_append,run_append,run_back]
    exact anchored (t.page b) (List.all_eq_true.mp h.1.2 b hb) i)
    (beq_iff_eq.mp hc) (back (word i.val t.main.pairs) ++ w)
  simp only [turns,List.map_append,run_append,run_back] at out
  exact out

theorem allShifts (db : NineTest.Complete NineRoutes.db) {ts : List Pack}
    (ok : ts.all ok = true) {x : Entry}
    (h : x ∈ (ts.map Pack.main).flatMap Page.entries) (w : Block) :
    within (run (keyState x.1 x.2) (turns w)) 23 := by
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
  obtain ⟨t,ht,rfl⟩ := List.mem_map.mp hp
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact sound db (List.all_eq_true.mp ok t ht) i w

end Fto.Physical.KeyBatch.FourteenTail
