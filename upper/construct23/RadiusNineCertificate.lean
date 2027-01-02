import MultiheadBlocks

namespace Fto.Construct23.RadiusNineCertificate
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.MultiheadBlocks
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

structure Entry where
  c : Shell.Index
  e : Edge
  x : List Shift
  k₀ : List Move
  k₁ : List Move

def Good (a₀ a₁ : State) (r₀ r₁ : Fin 12) (z : Entry) : Prop :=
  (∀ j : Tip, cWord z.x j = Shell.perm z.c j) ∧ eWord z.x = z.e ∧
  z.k₀.length ≤ 23 ∧ z.k₁.length ≤ 23 ∧
  (∀ j : Site, run a₀ (z.x.map bmove) j = run (frame r₀) z.k₀ j) ∧
  (∀ j : Site, run a₁ (z.x.map bmove) j = run (frame r₁) z.k₁ j)

def Covers (lo n : Nat) (xs : List Entry) : Prop :=
  ∀ i : Fin n, ∀ e : Edge,
    let c := Fin.ofNat 11520 (lo + i.val)
    (Shell.reach c).testBit (Shell.addr 9 e) = true ∨
      ∃ z ∈ xs, z.c = c ∧ z.e = e

instance (a b : State) (r t : Fin 12) (z : Entry) : Decidable (Good a b r t z) := by
  unfold Good
  infer_instance

instance (lo n : Nat) (xs : List Entry) : Decidable (Covers lo n xs) := by
  unfold Covers
  infer_instance

/-- A bitset of the supplied repairs at one corner coordinate. -/
def mask (c : Shell.Index) : List Entry → Nat
  | [] => 0
  | z :: zs => (if z.c = c then 2^z.e.val else 0) ||| mask c zs

theorem mask_bit (c : Shell.Index) (e : Edge) (xs : List Entry) :
    (mask c xs).testBit e.val = true ↔ ∃ z ∈ xs, z.c = c ∧ z.e = e := by
  induction xs with
  | nil => simp [mask]
  | cons z zs ih =>
    by_cases hc : z.c = c
    · by_cases he : z.e = e
      · simp [mask, hc, he, Nat.testBit_or, Nat.testBit_two_pow]
      · have hn : z.e.val ≠ e.val := fun h => he (Fin.ext h)
        simp [mask, hc, he, hn, Nat.testBit_or, Nat.testBit_two_pow, ih]
    · simp [mask, hc, Nat.testBit_or, ih]

def rowCheck (c : Shell.Index) (xs : List Entry) : Bool :=
  ((((Shell.reach c >>> (81*9)) ||| mask c xs) % 2^81) == 2^81-1)

theorem row_sound (c : Shell.Index) (xs : List Entry) (h : rowCheck c xs = true)
    (e : Edge) :
    (Shell.reach c).testBit (Shell.addr 9 e) = true ∨
      ∃ z ∈ xs, z.c = c ∧ z.e = e := by
  have h' : (((Shell.reach c >>> (81*9)) ||| mask c xs) % 2^81) = 2^81-1 :=
    beq_iff_eq.mp h
  have hb := congrArg (fun n : Nat => n.testBit e.val) h'
  have full : ∀ i : Edge, (2^81-1 : Nat).testBit i.val = true := by decide +kernel
  simp only [Nat.testBit_mod_two_pow, Nat.testBit_or, Nat.testBit_shiftRight,
    e.isLt, decide_true, Bool.true_and, full] at hb
  rcases Bool.or_eq_true_iff.mp hb with h | h
  · exact Or.inl h
  · exact Or.inr ((mask_bit c e xs).mp h)

theorem covers_of_rows (lo n : Nat) (xs : List Entry)
    (h : ∀ i : Fin n, rowCheck (Fin.ofNat 11520 (lo+i.val)) xs = true) :
    Covers lo n xs := fun i e => row_sound _ xs (h i) e

theorem covers_mono {lo n : Nat} {xs ys : List Entry}
    (h : Covers lo n xs) (sub : ∀ z ∈ xs, z ∈ ys) : Covers lo n ys := by
  intro i e
  rcases h i e with h | ⟨z,hz,hc,he⟩
  · exact Or.inl h
  · exact Or.inr ⟨z,sub z hz,hc,he⟩

theorem covers_join {lo n m : Nat} {xs ys : List Entry}
    (h : Covers lo n xs) (g : Covers (lo+n) m ys) :
    Covers lo (n+m) (xs ++ ys) := by
  intro i e
  by_cases hi : i.val < n
  · exact covers_mono h (fun z hz => List.mem_append_left _ hz) ⟨i.val,hi⟩ e
  · have hi' : i.val - n < m := by have := i.isLt; omega
    have eq : lo + n + (i.val - n) = lo + i.val := by omega
    have h' := covers_mono g (fun z hz => List.mem_append_right xs hz) ⟨_,hi'⟩ e
    simpa only [eq] using h'

theorem good_join {a b : State} {r t : Fin 12} {xs ys : List Entry}
    (h : ∀ z ∈ xs, Good a b r t z) (g : ∀ z ∈ ys, Good a b r t z) :
    ∀ z ∈ xs ++ ys, Good a b r t z := by
  intro z hz
  rcases List.mem_append.mp hz with hz | hz
  · exact h z hz
  · exact g z hz

theorem conclude (r t : Fin 12) (h k : List Move)
    (hc : h.length ≤ 14) (xs : List Entry)
    (cover : Covers 0 11520 xs)
    (ok : ∀ z ∈ xs, Good (run (frame r) h) (run (frame t) k) r t z)
    (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run (run (frame r) h) w) 23 := by
  apply coveredAt r h 9 (by decide) (by omega) ?_ w hw
  intro c e hc
  have co := cover ⟨c.val,c.isLt⟩ e
  have ce : Fin.ofNat 11520 (0+c.val) = c := by
    apply Fin.ext
    simp
  rw [ce] at co
  rcases co with co | ⟨z,hz,hzc,hze⟩
  · rw [hc] at co
    contradiction
  obtain ⟨hx,he,hk,hl,h₀,h₁⟩ := ok z hz
  exact ⟨z.x,z.k₀, (funext hx).trans (by rw [hzc]),
    he.trans hze,hk,funext h₀⟩

end Fto.Construct23.RadiusNineCertificate
