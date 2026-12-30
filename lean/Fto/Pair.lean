import Fto.ShellProof

/- A-only orbit covers with arbitrary short representatives, and one
   explicit pair of centres covering 933,120 shifts by two balls of radius 9. -/
namespace Fto.Pair
open Fto.Algebra Fto.Shell

/-- An entry gives a path from the base and a radius around its endpoint. -/
abbrev Ball := List Shift × Fin 11

/-- Move the reachability bitsets for a path's endpoint back to the base.
    A move permutes the trits and advances the depth in the BFS recurrence.
    Shifting back by one layer keeps only the permutation of the trits. -/
def net (c : Index) : List Shift → Nat
  | [] => shells c
  | m :: ms => forward m (net (prev c m) ms) >>> 81

def union (c : Index) : List Ball → Nat
  | [] => 0
  | (p,d) :: more => (net c p >>> (81*d.val)) ||| union c more

def hit (db : List Ball) (c : Index) := (union c db % 2^81 == 2^81-1)

/-- Native moves [0,10,9,0], corresponding to R U' L' R in the native
    engine's naming convention. -/
def bridge : List Shift := [0,6,5,0]
def two : List Ball := [([],9),(bridge,9)]

-- Most of the rows already have full coverage from the first centre.
private def fast (c : Index) :=
  ((shells c >>> 729) % 2^81 == 2^81-1) || hit two c

private def part9 (lo : Nat) :=
  (List.range 360).all fun i => fast (Fin.ofNat 11520 (lo+i))

private def Range9 (lo hi : Nat) :=
  ∀ i, lo ≤ i → i < hi → fast (Fin.ofNat 11520 i) = true

private theorem block9 (lo : Nat) (h : part9 lo = true) : Range9 lo (lo+360) := by
  intro i ha hb
  have ok : fast (Fin.ofNat 11520 (lo+(i-lo))) = true :=
    List.all_eq_true.mp h (i-lo) (List.mem_range.mpr (by omega))
  rwa [Nat.add_sub_of_le ha] at ok

private theorem join9 {lo mid hi : Nat} (l : Range9 lo mid) (r : Range9 mid hi) :
    Range9 lo hi := by
  intro i ha hb
  by_cases h : i < mid
  · exact l i ha h
  · exact r i (by omega) hb

set_option maxHeartbeats 20000000
set_option maxRecDepth 8192
private theorem p0 : part9 0 = true := by decide +kernel
private theorem p360 : part9 360 = true := by decide +kernel
private theorem p720 : part9 720 = true := by decide +kernel
private theorem p1080 : part9 1080 = true := by decide +kernel
private theorem p1440 : part9 1440 = true := by decide +kernel
private theorem p1800 : part9 1800 = true := by decide +kernel
private theorem p2160 : part9 2160 = true := by decide +kernel
private theorem p2520 : part9 2520 = true := by decide +kernel
private theorem p2880 : part9 2880 = true := by decide +kernel
private theorem p3240 : part9 3240 = true := by decide +kernel
private theorem p3600 : part9 3600 = true := by decide +kernel
private theorem p3960 : part9 3960 = true := by decide +kernel
private theorem p4320 : part9 4320 = true := by decide +kernel
private theorem p4680 : part9 4680 = true := by decide +kernel
private theorem p5040 : part9 5040 = true := by decide +kernel
private theorem p5400 : part9 5400 = true := by decide +kernel
private theorem p5760 : part9 5760 = true := by decide +kernel
private theorem p6120 : part9 6120 = true := by decide +kernel
private theorem p6480 : part9 6480 = true := by decide +kernel
private theorem p6840 : part9 6840 = true := by decide +kernel
private theorem p7200 : part9 7200 = true := by decide +kernel
private theorem p7560 : part9 7560 = true := by decide +kernel
private theorem p7920 : part9 7920 = true := by decide +kernel
private theorem p8280 : part9 8280 = true := by decide +kernel
private theorem p8640 : part9 8640 = true := by decide +kernel
private theorem p9000 : part9 9000 = true := by decide +kernel
private theorem p9360 : part9 9360 = true := by decide +kernel
private theorem p9720 : part9 9720 = true := by decide +kernel
private theorem p10080 : part9 10080 = true := by decide +kernel
private theorem p10440 : part9 10440 = true := by decide +kernel
private theorem p10800 : part9 10800 = true := by decide +kernel
private theorem p11160 : part9 11160 = true := by decide +kernel

private theorem ranges : Range9 0 11520 :=
  (join9 (join9 (join9 (join9 (join9
  (block9 0 p0)
  (block9 360 p360)) (join9
  (block9 720 p720)
  (block9 1080 p1080))) (join9 (join9
  (block9 1440 p1440)
  (block9 1800 p1800)) (join9
  (block9 2160 p2160)
  (block9 2520 p2520)))) (join9 (join9 (join9
  (block9 2880 p2880)
  (block9 3240 p3240)) (join9
  (block9 3600 p3600)
  (block9 3960 p3960))) (join9 (join9
  (block9 4320 p4320)
  (block9 4680 p4680)) (join9
  (block9 5040 p5040)
  (block9 5400 p5400))))) (join9 (join9 (join9 (join9
  (block9 5760 p5760)
  (block9 6120 p6120)) (join9
  (block9 6480 p6480)
  (block9 6840 p6840))) (join9 (join9
  (block9 7200 p7200)
  (block9 7560 p7560)) (join9
  (block9 7920 p7920)
  (block9 8280 p8280)))) (join9 (join9 (join9
  (block9 8640 p8640)
  (block9 9000 p9000)) (join9
  (block9 9360 p9360)
  (block9 9720 p9720))) (join9 (join9
  (block9 10080 p10080)
  (block9 10440 p10440)) (join9
  (block9 10800 p10800)
  (block9 11160 p11160))))))

theorem twoCover : ∀ c, hit two c = true := by
  intro c
  have h := ranges c.val (Nat.zero_le _) c.isLt
  have hfin : Fin.ofNat 11520 c.val = c := Fin.ext (Nat.mod_eq_of_lt c.isLt)
  rw [hfin,fast,Bool.or_eq_true] at h
  rcases h with h|h
  · apply beq_iff_eq.mpr
    apply Nat.eq_of_testBit_eq
    intro j
    have hb := congrArg (fun x : Nat => x.testBit j) (eq_of_beq h)
    rw [Nat.testBit_mod_two_pow,Nat.testBit_two_pow_sub_one] at hb ⊢
    change (decide (j < 81) && ((shells c >>> 729) ||| _).testBit j) = decide (j < 81)
    rw [Nat.testBit_or]
    cases hlt : decide (j < 81) <;> simp [hlt] at hb ⊢
    exact Or.inl hb
  · exact h

private theorem extract (c : Index) (db : List Ball) (e : Edge)
    (h : (union c db).testBit e.val = true) :
    ∃ a ∈ db, (net c a.1).testBit (addr a.2.val e) = true := by
  induction db with
  | nil => simp [union] at h
  | cons a db ih =>
    obtain ⟨p,d⟩ := a
    rw [union,Nat.testBit_or,Bool.or_eq_true,Nat.testBit_shiftRight] at h
    rcases h with h|h
    · exact ⟨(p,d),by simp,h⟩
    · obtain ⟨a,ha,hbit⟩ := ih h
      exact ⟨a,List.mem_cons_of_mem _ ha,hbit⟩

private theorem back_length (w : List Shift) : (back w).length = w.length := by
  induction w with
  | nil => rfl
  | cons m w ih => simp [back,ih]

variable (valid : ∀ c, checks c = true)
include valid

/-- A set bit gives a short path from the indicated centre to the required
    corner permutation and four trits. Only soundness of the BFS table is used. -/
theorem fromBall (p : List Shift) (c : Index) (d : Fin 11) (e : Edge)
    (h : (net c p).testBit (addr d.val e) = true) :
    ∃ w : List Shift, w.length ≤ d.val ∧ cWord (p ++ w) = perm c ∧ eWord (p ++ w) = e := by
  induction p generalizing c e with
  | nil =>
    have he : (reach c).testBit (addr d.val e) = true := by
      rw [reach,Nat.testBit_or,Bool.or_eq_true]
      exact Or.inl h
    exact witness valid d.val (by omega) c e he
  | cons m p ih =>
    rw [net,Nat.testBit_shiftRight] at h
    rw [show 81 + addr d.val e = addr (d.val+1) e by unfold addr; omega] at h
    have hs := bitStep (d := d) (m := m) (r := net (prev c m) p) (e := e) h
    obtain ⟨w,hw,hc,he⟩ := ih (prev c m) (shift (undo m) e) hs
    refine ⟨w,hw,?_,?_⟩
    · rw [List.cons_append,cWord,hc]
      exact funext (cornerPrev valid c m)
    · rw [List.cons_append,eWord,he,unshift]

/-- A covering family may use any relative displacements and different
    radii. Its check is shared by every orbit, independent of the base s. -/
theorem cover (s : State) (budget : Nat) (db : List Ball)
    (inside : ∀ a ∈ db, ∃ n, within (run s (a.1.map move)) n ∧ a.2.val + n ≤ budget)
    (full : ∀ c, hit db c = true) (w : List Shift) :
    within (run s (w.map move)) budget := by
  obtain ⟨c,hc⟩ := represented valid w
  let e := eWord w
  have hmask : union c db % 2^81 = 2^81-1 := eq_of_beq (full c)
  have hh := congrArg (fun bits : Nat => bits.testBit e.val) hmask
  have he : decide (e.val < 81) = true := decide_eq_true e.isLt
  simp only [Nat.testBit_mod_two_pow,Nat.testBit_two_pow_sub_one,he,Bool.true_and] at hh
  obtain ⟨a,ha,hit⟩ := extract c db e hh
  obtain ⟨n,hn,hle⟩ := inside a ha
  obtain ⟨q,hq,hcorner,hedge⟩ := fromBall valid a.1 c a.2 e hit
  have same := sameRun (hcorner.trans hc) hedge s
  rw [List.map_append,run_append] at same
  rw [← same]
  refine prepend (u := (back q).map move) (n := n) ?_ ?_
  · rw [run_back]
    exact hn
  · rw [List.length_map,back_length]
    exact Nat.le_trans (Nat.add_le_add_right hq n) hle

/-- With n = 13, two short solutions prove a 22-turn guarantee over
    the entire A-only orbit. With n = 23, they give a 32-turn guarantee. -/
theorem twoWitnesses (s : State) {n : Nat}
    (hs : within s n) (ht : within (run s [0,10,9,0]) n) (w : List Shift) :
    within (run s (w.map move)) (n+9) := by
  apply cover valid s _ two _ twoCover w
  intro a ha
  simp only [two,List.mem_cons,List.not_mem_nil,or_false] at ha
  rcases ha with rfl|rfl
  · exact ⟨n,hs,Nat.le_of_eq (Nat.add_comm 9 n)⟩
  · exact ⟨n,ht,Nat.le_of_eq (Nat.add_comm 9 n)⟩
end Fto.Pair
