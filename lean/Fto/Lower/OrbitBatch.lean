import Fto.FamilyCertificate
import Fto.Symmetry

/-! One replay per representative. Stack its symmetry images, then
route the stack into the checked corner-table order. As in CornerTable,
a single path of the byte network serves all 24 columns, and an extra
column excludes padding. The masks and action list are untrusted. -/
namespace Fto.Lower.OrbitBatch
open Fibre Sliced

abbrev Stage := Nat × Nat

private def shuffle (x : Nat) (a : Stage) :=
  choose (choose x (x >>> (8*a.1)) (mask 49152 a.2 0))
    (x <<< (8*a.1)) (mask 49152 (a.2 <<< (8*a.1)) 0)

private def cost (w : List Stage) := (w.map Prod.fst).sum

private theorem right (x i d : Nat) :
    byte (x >>> (8*d)) i = byte x (i+d) := by
  simp only [byte, ← Nat.shiftRight_add, Nat.mul_add, Nat.add_comm (8*d)]

private theorem left (x i d : Nat) :
    byte (x <<< (8*d)) i = if d ≤ i then byte x (i-d) else 0 := by
  split
  · obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le ‹d ≤ i›
    simp only [byte, Nat.mul_add, Nat.shiftRight_add, Nat.add_sub_cancel_left]
    simp only [Nat.shiftRight_eq_div_pow,
      Nat.shiftLeft_eq, Nat.mul_div_cancel _ (Nat.two_pow_pos _)]
  · apply Nat.eq_of_testBit_eq
    intro j
    simp only [byte, show 256 = 2^8 from rfl, Nat.testBit_mod_two_pow,
      Nat.testBit_shiftRight, Nat.testBit_shiftLeft, Nat.zero_testBit]
    by_cases h : j < 8
    · simp [h,show ¬ 8*d ≤ 8*i+j by omega]
    · simp [h]

private theorem source (w : List Stage) (i : Nat) (hi : i + cost w < 49152) :
    ∃ j, ∀ x, byte (w.foldr (fun a y => shuffle y a) x) i = byte x j := by
  induction w generalizing i with
  | nil => exact ⟨i,fun _ => rfl⟩
  | cons a w ih =>
    simp only [cost,List.map_cons,List.sum_cons] at hi
    change i + (a.1 + cost w) < 49152 at hi
    have lt : i < 49152 := by omega
    simp only [List.foldr_cons,shuffle,
      byte_choose lt (by decide : 0 < 256),left,right]
    by_cases he : a.1 ≤ i
    · simp only [he, ↓reduceIte]
      split
      · split
        · exact ih i (by omega)
        · exact ih (i+a.1) (by omega)
      · exact ih (i-a.1) (by omega)
    · simp only [he, ↓reduceIte]
      split
      · exact ih i (by omega)
      · exact ih (i+a.1) (by omega)

def route (w : List Stage) (x : Nat) := w.foldr (fun a y => shuffle y a) x

private theorem high {x i : Nat} (h : x < 2^(8*i)) : byte x i = 0 := by
  simp [byte,Nat.shiftRight_eq_div_pow,Nat.div_eq_of_lt h]

private theorem byte_low (x i n : Nat) (hi : i < n) :
    byte (x % 256^n) i = byte x i := by
  apply Nat.eq_of_testBit_eq
  intro j
  simp only [byte, show 256 = 2^8 from rfl, ← Nat.pow_mul,
    Nat.testBit_mod_two_pow, Nat.testBit_shiftRight]
  by_cases hj : j < 8
  · simp [hj] <;> omega
  · simp [hj]

abbrev Action := Symmetry.Index

def stack (n : Nat) (f : Action → Nat) : List Action → Nat
  | [] => 0
  | g :: gs => (f g % 256^n) ^^^ (stack n f gs <<< (8*n))

private theorem pick (n : Nat) (gs : List Action) (i : Nat) (hi : i < n*gs.length) :
    ∃ g ∈ gs, ∃ j : Fin n, ∀ f, byte (stack n f gs) i = byte (f g) j.val := by
  induction gs generalizing i with
  | nil => simp at hi
  | cons g gs ih =>
    by_cases h : i < n
    · refine ⟨g,by simp,⟨i,h⟩,?_⟩
      intro f
      simp only [stack,byte_xor,left,byte_low _ _ _ h,ite_eq_right (Nat.not_le.mpr h),Nat.xor_zero]
    · simp only [List.length_cons,Nat.mul_succ] at hi
      obtain ⟨a,ha,j,e⟩ := ih (i-n) (by omega)
      refine ⟨a,List.mem_cons_of_mem _ ha,j,?_⟩
      intro f
      have small : f g % 256^n < 2^(8*i) := by
        apply Nat.lt_of_lt_of_le (Nat.mod_lt _ (Nat.pow_pos (by decide)))
        rw [show 256 = 2^8 from rfl,← Nat.pow_mul]
        exact Nat.pow_le_pow_right (by decide) (by omega)
      rw [stack,byte_xor,left,ite_eq_left (by omega),high small,Nat.zero_xor,e]

/-- Parallel replacement of the eight corner colours. -/
def paint (g : Action) (n x : Nat) : Nat → Nat
  | 0 => 0
  | k+1 => choose (ones n * Symmetry.col g k) (paint g n x k) (mask n x k)

private theorem painted {n i : Nat} (hi : i < n) (g : Action) (x k : Nat)
    (hk : k ≤ 8) (h : byte x i < k) :
    byte (paint g n x k) i = Symmetry.col g (byte x i) := by
  induction k with
  | zero => omega
  | succ k ih =>
    have col : Symmetry.col g k < 256 := Nat.mod_lt _ (by decide)
    rw [paint,byte_choose hi (by omega),byte_repeat hi col]
    split
    · rename_i e; rw [e]
    · exact ih (by omega) (by omega)

def starts (b : State) (n : Nat) (r : Rows) : Rows := fun p =>
  if p < 24 then r p else ones n * b (Fin.ofNat 60 p)

def picture (n : Nat) (r : Rows) (p : Site) (g : Action) :=
  paint g n (r (Symmetry.pos g p).val) 8

def Small (n : Nat) (r : Rows) : Prop :=
  ∀ p : Fin 24, r p.val &&& (ones n * 7) = r p.val

private theorem small {n : Nat} {r : Rows} (h : Small n r) (j : Fin n)
    (p : Site) (hp : p.val < 24) : byte (r p.val) j.val < 8 := by
  have e := congrArg (fun x => byte x j.val) (h ⟨p.val,hp⟩)
  change byte (r p.val &&& _) j.val = _ at e
  rw [byte_and,byte_repeat j.isLt (by decide : 7 < 256)] at e
  rw [← e]
  exact Nat.lt_succ_of_le Nat.and_le_right

def Stable (b : State) (gs : List Action) : Prop :=
  ∀ g ∈ gs, ∀ p : Site, ((Symmetry.pos g p).val < 24 ↔ p.val < 24) ∧
    (24 ≤ p.val → Symmetry.act g b p = b p)

def Routed (n : Nat) (r : Rows) (gs : List Action) (w : List Stage) : Prop :=
  (w.map Prod.fst).sum ≤ 37632 ∧
  ones (n*gs.length) < 2^(8*(n*gs.length)) ∧
  route w (ones (n*gs.length)) % 256^11520 = ones 11520 ∧
  ∀ p : Fin 24, route w (stack n (picture n r (Fin.ofNat 60 p.val)) gs) % 256^11520 =
    cornerRows p.val

private theorem assign {n : Nat} {r : Rows} {gs : List Action} {w : List Stage}
    (cert : Routed n r gs w) (i : Fin 11520) :
    ∃ g ∈ gs, ∃ j : Fin n, ∀ p : Site, p.val < 24 →
      byte (picture n r p g) j.val = corner i p := by
  obtain ⟨hc,upper,ho,hp⟩ := cert
  change cost w ≤ 37632 at hc
  obtain ⟨k,hk⟩ := source w i.val (by omega)
  change ∀ x, byte (route w x) i.val = byte x k at hk
  have eq (x : Nat) : byte (route w x % 256^11520) i.val = byte x k :=
    (byte_low _ _ _ i.isLt).trans (hk x)
  have bound : k < n*gs.length := by
    have e := eq (ones (n*gs.length))
    rw [ho] at e
    have hi := byte_repeat i.isLt (by decide : 1 < 256)
    rw [Nat.mul_one,e] at hi
    apply Classical.byContradiction
    intro hn
    have hlt : ones (n*gs.length) < 2^(8*k) := Nat.lt_of_lt_of_le upper
      (Nat.pow_le_pow_right (by decide) (by omega))
    exact absurd ((high hlt).symm.trans hi) (by decide)
  obtain ⟨g,hg,j,hj⟩ := pick n gs k bound
  refine ⟨g,hg,j,?_⟩
  intro p h
  have e := hp ⟨p.val,h⟩
  change route w (stack n (picture n r (Fin.ofNat 60 p.val)) gs) % 256^11520 =
    cornerRows p.val at e
  rw [show Fin.ofNat 60 p.val = p from Fin.ext (Nat.mod_eq_of_lt p.isLt)] at e
  change _ = byte (cornerRows p.val) i.val
  rw [← e,eq,hj]

/-- The packed corner routing is independent of the base and its
solution words. Reuse it for any base fixed by the supplied actions.
The actions need not form a group or exhaust the stabilizer. -/
theorem family {b : State} {n : Nat} {r : Rows} {gs : List Action} {w : List Stage}
    (bound : ∀ p, b p < 60) (stable : Stable b gs)
    (valid : Small n r) (routed : Routed n r gs w)
    (hits : ∀ j : Fin n, within (lane (starts b n r) j.val) 23)
    {s : State} (hs : legal s) (hb : sameBase s b) : within s 23 := by
  apply FamilyCertificate.family b bound _ hs hb
  intro i
  obtain ⟨g,hg,j,e⟩ := assign routed i
  have hit := hits j
  have labels : ∀ p, lane (starts b n r) j.val p < 60 := by
    intro p
    by_cases h : p.val < 24
    · simp only [lane,starts,h,↓reduceIte]
      exact Nat.lt_trans (small valid j p h) (by decide)
    · have hp := bound (Fin.ofNat 60 p.val)
      simp only [lane,starts,h,↓reduceIte,
        byte_repeat j.isLt (Nat.lt_trans hp (by decide : 60 < 256))]
      exact hp
  have image := Symmetry.expand labels hit g
  suffices Symmetry.act g (lane (starts b n r) j.val) = join b (corner i) by rwa [this] at image
  funext p
  have a := stable g hg p
  by_cases h : p.val < 24
  · have hpos := a.1.mpr h
    have eq := e p h
    rw [picture,painted j.isLt _ _ _ (by decide) (small valid j _ hpos)] at eq
    simpa only [Symmetry.act,lane,starts,join,h,hpos,↓reduceIte] using eq
  · have hpos := mt a.1.mp h
    have he : Fin.ofNat 60 (Symmetry.pos g p).val = Symmetry.pos g p :=
      Fin.ext (Nat.mod_eq_of_lt (Symmetry.pos g p).isLt)
    simp only [Symmetry.act,lane,starts,join,h,hpos,↓reduceIte,he,
      byte_repeat j.isLt (Nat.lt_trans (bound (Symmetry.pos g p)) (by decide : 60 < 256))]
    exact a.2 (by omega)

end Fto.Lower.OrbitBatch
