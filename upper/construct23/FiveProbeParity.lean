import SixProbe

/-! Orientation parity removes the extra bit for words in the B generators. -/
namespace Fto.Construct23.FiveProbeParity
open Fto Fto.Algebra Fto.Construct23.SixProbe

private def which (i : Tip) : Fin 6 × Bool :=
  ([(1,true),(3,false),(5,false),(0,true),(2,false),(5,true),
    (0,false),(3,true),(4,true),(1,false),(2,true),(4,false)] :
    List (Fin 6 × Bool)).getD i.val (0,false)

private def expand (n : Fin 64) (i : Tip) : Bool :=
  n.val.testBit (which i).1.val ^^ (which i).2

private def sum6 (b : Tip → Bool) : Bool :=
  b (probe 0) ^^ b (probe 1) ^^ b (probe 2) ^^
    b (probe 3) ^^ b (probe 4) ^^ b (probe 5)

private def pack (a b c d e f : Bool) : Fin 64 :=
  Fin.ofNat 64 (a.toNat + 2*b.toNat + 4*c.toNat + 8*d.toNat +
    16*e.toNat + 32*f.toNat)

private theorem read_pack : ∀ (a b c d e f : Bool) (j : Fin 6),
    (pack a b c d e f).val.testBit j.val =
      ([a,b,c,d,e,f] : List Bool).getD j.val false := by decide +kernel

private def encode (b : Tip → Bool) :=
  pack (b (probe 0)) (b (probe 1)) (b (probe 2))
    (b (probe 3)) (b (probe 4)) (b (probe 5))

private theorem at_probe : ∀ (n : Fin 64) (j : Fin 6),
    expand n (probe j) = n.val.testBit j.val := by decide +kernel

private theorem expand_flip : ∀ (n : Fin 64) (i : Tip),
    expand n (flip i) = !(expand n i) := by decide +kernel

private theorem encoded_probe (b : Tip → Bool) (j : Fin 6) :
    expand (encode b) (probe j) = b (probe j) := by
  rw [at_probe, encode, read_pack]
  have cases6 : ∀ j : Fin 6, j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 ∨ j = 4 ∨ j = 5 := by
    decide +kernel
  rcases cases6 j with h|h|h|h|h|h <;> subst j <;> rfl

private theorem expand_encode (b : Tip → Bool)
    (hb : ∀ i, b (flip i) = !(b i)) : ∀ i, expand (encode b) i = b i := by
  intro i
  obtain ⟨j,h|h⟩ := probe_cover i
  · rw [h, encoded_probe]
  · rw [h, expand_flip, encoded_probe, hb]

private theorem expand_turn : ∀ (n : Fin 64) (m : Shift),
    sum6 (fun i => expand n (turn m i)) = sum6 (expand n) := by decide +kernel

private theorem sum_turn (b : Tip → Bool) (hb : ∀ i, b (flip i) = !(b i))
    (m : Shift) : sum6 (fun i => b (turn m i)) = sum6 b := by
  have h := expand_turn (encode b) m
  have eq : expand (encode b) = b := funext (expand_encode b hb)
  rw [eq] at h
  exact h

private theorem turn_flip (m : Shift) (i : Tip) :
    turn m (flip i) = flip (turn m i) := (flip_corner (move m) i).symm

private theorem sum_word (w : List Shift) (b : Tip → Bool)
    (hb : ∀ i, b (flip i) = !(b i)) : sum6 (fun i => b (cWord w i)) = sum6 b := by
  induction w generalizing b with
  | nil => rfl
  | cons m w ih =>
    have hb' : ∀ i, (fun j => b (turn m j)) (flip i) =
        !((fun j => b (turn m j)) i) := by
      intro i
      change b (turn m (flip i)) = !(b (turn m i))
      rw [turn_flip, hb]
    exact (ih (fun i => b (turn m i)) hb').trans (sum_turn b hb m)

private theorem last_bit {u v : List Shift}
    (h : CornerFingerprint.key (cWord u) = CornerFingerprint.key (cWord v)) :
    orientation (cWord u (probe 5)) = orientation (cWord v (probe 5)) := by
  have hp : ∀ j : Fin 5, cWord u (probe (Fin.castLE (by decide) j)) =
      cWord v (probe (Fin.castLE (by decide) j)) := by
    intro j
    have hj := congrFun h j
    unfold CornerFingerprint.key at hj
    have hpj : (CornerFingerprint.probes j).2 = probe (Fin.castLE (by decide) j) :=
      (by decide +kernel : ∀ j : Fin 5,
        (CornerFingerprint.probes j).2 = probe (Fin.castLE (by decide) j)) j
    have inj : ∀ (j : Fin 5) (a b : Tip),
        (tipSite (CornerFingerprint.probes j).1 a).val / 2 =
        (tipSite (CornerFingerprint.probes j).1 b).val / 2 → a = b := by decide +kernel
    rw [hpj] at hj
    exact inj j _ _ hj
  have hb : ∀ i, orientation (flip i) = !(orientation i) := by decide +kernel
  have hu := sum_word u orientation hb
  have hv := sum_word v orientation hb
  have eq : sum6 (fun i => orientation (cWord u i)) =
      sum6 (fun i => orientation (cWord v i)) := hu.trans hv.symm
  have h0 := hp 0
  have h1 := hp 1
  have h2 := hp 2
  have h3 := hp 3
  have h4 := hp 4
  unfold sum6 at eq
  change cWord u (probe 0) = cWord v (probe 0) at h0
  change cWord u (probe 1) = cWord v (probe 1) at h1
  change cWord u (probe 2) = cWord v (probe 2) at h2
  change cWord u (probe 3) = cWord v (probe 3) at h3
  change cWord u (probe 4) = cWord v (probe 4) at h4
  dsimp only at eq
  rw [h0,h1,h2,h3,h4] at eq
  exact Bool.xor_right_inj.mp eq

/-- The five native probes suffice for actual B words. The claim is not
    injectivity on arbitrary functions or arbitrary unverified table rows. -/
theorem same_corner {u v : List Shift}
    (h : CornerFingerprint.key (cWord u) = CornerFingerprint.key (cWord v)) :
    cWord u = cWord v := SixProbe.same_corner_five_bit h (last_bit h)

/-- Every certified shell action has a representing B word. Consequently
    the same five-probe test is sound on the native shell bank. -/
private theorem represented (c : Shell.Index) : ∃ w : List Shift, cWord w = Shell.perm c := by
  have hit : (Shell.reach c).testBit (Shell.addr 11 0) = true := by
    rw [Shell.reach, Nat.testBit_or, Bool.or_eq_true]
    exact Or.inr ((by decide +kernel : ∀ e : Edge,
      (((2^81-1) <<< 891) : Nat).testBit (Shell.addr 11 e) = true) 0)
  obtain ⟨w,_,hw,_⟩ := Shell.witness HA.valid 11 (by decide) c 0 hit
  exact ⟨w,hw⟩

theorem same_shell_corner {c d : Shell.Index}
    (h : CornerFingerprint.key (Shell.perm c) = CornerFingerprint.key (Shell.perm d)) :
    Shell.perm c = Shell.perm d := by
  obtain ⟨u,hu⟩ := represented c
  obtain ⟨v,hv⟩ := represented d
  rw [← hu, ← hv] at h ⊢
  exact same_corner h

theorem same_physical {u v : List Shift}
    (hc : CornerFingerprint.key (cWord u) = CornerFingerprint.key (cWord v))
    (he : eWord u = eWord v) (s : State) (hs : Fto.Construct23.CheckerSideSwap.bounded s) :
    run s (u.map Fto.Construct23.CheckerSideSwap.bmove) =
      run s (v.map Fto.Construct23.CheckerSideSwap.bmove) :=
  Fto.Construct23.CheckerSideSwap.same_run (same_corner hc) he s hs

#print axioms same_physical
#print axioms same_shell_corner
end Fto.Construct23.FiveProbeParity
