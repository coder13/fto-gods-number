import Fto.Thin9

namespace Fto.PairNine
open Algebra Shell Multi
attribute [local irreducible] page

/-- Five tip images and the four trits. Any collisions are harmless. -/
def signature (c : Tip → Tip) (e : Fin 4 → Fin 3) : Nat :=
  (((((c 0).val * 12 + (c 1).val) * 12 + (c 2).val) * 12 + (c 3).val) * 12 +
    (c 4).val) * 81 + (e 0).val + 3*(e 1).val + 9*(e 2).val + 27*(e 3).val

def key (d : List Shift) := signature (cWord d) (offset (eWord d))

abbrev Inv := Index → Tip → Tip
abbrev Table := Nat → List Coord

def difference (inv : Inv) (p q : Coord) :=
  signature (perm p.1 ∘ inv q.1) (fun i => offset p.2 i - offset q.2 i)

def inverseOK (inv : Inv) (qs : List Coord) :=
  qs.all fun q => decide (∀ i : Tip, perm q.1 (inv q.1 i) = i)

def check (inv : Inv) (db : Table) (ps qs : List Coord) :=
  ps.all fun p => qs.all fun q => (db (difference inv p q)).contains p

def Complete (inv : Inv) (db : Table) (ps qs : List Coord) : Prop :=
  ∀ p ∈ ps, ∀ q ∈ qs, p ∈ db (difference inv p q)

variable {inv : Inv} {db : Table} {xs ys zs : List Coord}

theorem checked (h : check inv db xs ys = true) : Complete inv db xs ys := by
  intro p hp q hq
  exact List.contains_iff_mem.mp (List.all_eq_true.mp (List.all_eq_true.mp h p hp) q hq)

theorem joinLeft (a : Complete inv db xs zs) (b : Complete inv db ys zs) :
    Complete inv db (xs ++ ys) zs := by
  intro p hp
  exact (List.mem_append.mp hp).elim (a p) (b p)

theorem joinRight (a : Complete inv db zs xs) (b : Complete inv db zs ys) :
    Complete inv db zs (xs ++ ys) := by
  intro p hp q hq
  exact (List.mem_append.mp hq).elim (a p hp q) (b p hp q)

theorem joinInverse (a : inverseOK inv xs = true) (b : inverseOK inv ys = true) :
    inverseOK inv (xs ++ ys) = true := by
  simp only [inverseOK,List.all_append,Bool.and_eq_true] at *
  exact ⟨a,b⟩

private theorem trits (d w : List Shift) (i : Fin 4) :
    offset (eWord (d ++ w)) i - offset (eWord w) i = offset (eWord d) i := by
  induction d with
  | nil =>
    simp only [List.nil_append, eWord, offset_zero]
    exact (by decide : ∀ a : Fin 3, a - a = 0) _
  | cons m d ih =>
    rw [List.cons_append,eWord,eWord,offset_shift,offset_shift,← ih]
    exact (by decide : ∀ a b c : Fin 3, a + b - c = a - c + b) _ _ _

theorem tail {s : State} (hs : within s 13) (w : List Shift)
    (bad : ¬within (run s (w.map move)) 22) :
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

structure Valid (inv : Inv) (db : Table) : Prop where
  inverse : inverseOK inv Thin9.tails = true
  pairs : Complete inv db Thin9.tails Thin9.tails

variable {s : State} {d : List Shift}

private theorem cancelEdge (d w : List Shift) :
    eWord (d ++ (back d ++ w)) = eWord w := by
  induction d generalizing w with
  | nil => rfl
  | cons m d ih =>
    rw [back,List.append_assoc,List.cons_append,eWord,ih]
    exact unshift _ _

theorem otherTail (hd : within (run s (d.map move)) 13)
    {w : List Shift} (bad : ¬within (run s (w.map move)) 22)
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

theorem indexed (ok : Valid inv db) (hd : within (run s (d.map move)) 13)
    {w : List Shift} (bad : ¬within (run s (w.map move)) 22)
    {p : Coord} (hp : p ∈ Thin9.tails) (pcw : cWord w = perm p.1)
    (pew : eWord w = p.2) : p ∈ db (key d) := by
  obtain ⟨q,hq,pc,he⟩ := otherTail hd bad (p := p) pcw pew
  have hi := of_decide_eq_true (List.all_eq_true.mp ok.inverse q hq)
  have hc : perm p.1 ∘ inv q.1 = cWord d := by
    rw [pc]
    funext i
    simp only [Function.comp_apply,hi]
  have h := ok.pairs p hp q hq
  rw [difference,hc,he] at h
  exact h

theorem survivor (ok : Valid inv db) (hs : within s 13)
    (hd : within (run s (d.map move)) 13) (w : List Shift)
    (bad : ¬within (run s (w.map move)) 22) :
    ∃ p ∈ db (key d), AtShift s p (run s (w.map move)) := by
  obtain ⟨p,hp,pc,pe⟩ := tail hs w bad
  exact ⟨p,indexed ok hd bad hp pc pe,realizes s p w pc pe⟩

def residual (db : Table) (d a : List Shift) :=
  (db (key d)).filter fun p => (db (key a)).contains p

theorem tripleCover (ok : Valid inv db) (hs : within s 13)
    (hd : within (run s (d.map move)) 13) {a : List Shift}
    (ha : within (run s (a.map move)) 13)
    (rest : ∀ p ∈ residual db d a, ∀ t, AtShift s p t → within t 22)
    (w : List Shift) : within (run s (w.map move)) 22 := by
  apply Classical.byContradiction
  intro bad
  obtain ⟨p,hp,pc,pe⟩ := tail hs w bad
  have mem : p ∈ residual db d a := List.mem_filter.mpr
    ⟨indexed ok hd bad hp pc pe,List.contains_iff_mem.mpr (indexed ok ha bad hp pc pe)⟩
  exact bad (rest p mem _ (realizes s p w pc pe))

theorem disjoint (ok : Valid inv db) (hs : within s 13)
    (hd : within (run s (d.map move)) 13) {a : List Shift}
    (ha : within (run s (a.map move)) 13) (h : residual db d a = [])
    (w : List Shift) : within (run s (w.map move)) 22 := by
  apply tripleCover ok hs hd ha _ w
  simp [h]

theorem cover (ok : Valid inv db) (hs : within s 13)
    (hd : within (run s (d.map move)) 13)
    (rest : ∀ p ∈ db (key d), ∀ t, AtShift s p t → within t 22)
    (w : List Shift) : within (run s (w.map move)) 22 := by
  apply Classical.byContradiction
  intro bad
  obtain ⟨p,hp,ht⟩ := survivor ok hs hd w bad
  exact bad (rest p hp _ ht)

def third (db : Table) (d a : List Shift) :=
  (db (key d)).all fun p => (Pair.net p.1 a).testBit (addr 9 p.2)

theorem triple (ok : Valid inv db) (hs : within s 13)
    (hd : within (run s (d.map move)) 13) {a : List Shift}
    (ha : within (run s (a.map move)) 13) (hit : third db d a = true)
    (w : List Shift) : within (run s (w.map move)) 22 := by
  apply cover ok hs hd _ w
  intro p hp t ht
  obtain ⟨v,hl,hc,he⟩ := Pair.fromBall HA.valid a p.1 9 p.2 (List.all_eq_true.mp hit p hp)
  rw [Multi.unique ht (realizes s p (a ++ v) hc he),Coverage.turns,List.map_append,run_append]
  exact via _ ha v (k:=9) ⟨v,hl,rfl,rfl⟩

/-- Relative shifts can be supplied from a common base, as in Relative13. -/
theorem threeAnchors (ok : Valid inv db) (u v z : List Shift)
    (hu : within (run s (u.map move)) 13)
    (hv : within (run s (v.map move)) 13)
    (hz : within (run s (z.map move)) 13)
    (h : residual db (back u ++ v) (back u ++ z) = [])
    (w : List Shift) : within (run s (w.map move)) 22 := by
  have done := disjoint ok hu (d:=back u ++ v) (a:=back u ++ z)
    (by simpa only [List.map_append,run_append,run_back] using hv)
    (by simpa only [List.map_append,run_append,run_back] using hz) h (back u ++ w)
  simpa only [List.map_append,run_append,run_back] using done

/- Generate inverseOK once per secondary chunk and check once per rectangle
   of primary and secondary chunks. The two joins mirror Thin9.tails.
   This tiny rectangle tests digit order and the sign of the difference. -/
example : inverseOK (fun _ => id) [(0,13),(0,26)] = true := by decide +kernel

example : Complete (fun _ => id)
    (fun k => if k == 166536 || k == 166562 then [(0,13)] else [])
    [(0,13)] [(0,13),(0,26)] := checked (by decide +kernel)

end Fto.PairNine
