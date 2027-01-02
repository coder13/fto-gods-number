import EightRunPriced
import BOrbitKey

/-! Priced plans for arbitrary alternating checkerboard runs.
Each block retains its side, charged budget, and full corner/trit key.
The key's witness is nonempty, so replacing a run preserves its board
boundaries. No projection-only equality is used at a join. -/
namespace Fto.Construct23.LongHeadRunPlans
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.InterleavedProduct
open Fto.Construct23.ArrivalUnion (back back_length undo solved_goal)

set_option maxHeartbeats 2000000

abbrev Key := Shell.Index × Edge
abbrev Raw := Bool × {w : List Shift // w ≠ []}

def perform (s : State) (side : Bool) (w : List Shift) : State :=
  run s (w.map (if side then bmove else move))

/-- A nonempty checkerboard run can be shortened to at most eleven
    turns without changing its complete labelled action. Identity actions
    may need a nonempty inverse pair to retain the run boundary. -/
theorem compact_word (w : List Shift) (hn : w ≠ []) :
    ∃ v : List Shift, v ≠ [] ∧ v.length ≤ w.length ∧ v.length ≤ 11 ∧
      cWord v = cWord w ∧ eWord v = eWord w := by
  by_cases hw : w.length ≤ 11
  · exact ⟨w,hn,Nat.le_refl _,hw,rfl,rfl⟩
  obtain ⟨v,hv,hc,he⟩ := Shell.eleven Fto.HA.valid w
  by_cases hz : v = []
  · subst v
    refine ⟨[0,4],by decide,by simp; omega,by decide,?_,?_⟩
    · have hf : ∀ i, cWord ([0,4] : List Shift) i = cWord [] i := by decide +kernel
      exact (funext hf).trans hc
    · exact (by decide +kernel : eWord ([0,4] : List Shift) = eWord []).trans he
  · exact ⟨v,hz,by omega,hv,hc,he⟩

structure Block where
  side : Bool
  budget : Nat
  key : Key
  hit : ∃ w : List Shift, w ≠ [] ∧ w.length ≤ budget ∧ w.length ≤ 11 ∧
    cWord w = Shell.perm key.1 ∧ eWord w = key.2

/-- A small executable sufficient test for a nonempty run. The extra
    condition handles the identity key, whose shortest witness is empty. -/
def keyTest (d : Nat) (z : Key) : Bool :=
  (Shell.reach z.1).testBit (Shell.addr d z.2) &&
    decide (z.2 ≠ 0 ∨ (∃ i : Tip, Shell.perm z.1 i ≠ i) ∨ 2 ≤ d)

theorem checked_hit (d : Nat) (hd : d < 12) (z : Key) (h : keyTest d z = true) :
    ∃ w : List Shift, w ≠ [] ∧ w.length ≤ d ∧
      cWord w = Shell.perm z.1 ∧ eWord w = z.2 := by
  have hh : (Shell.reach z.1).testBit (Shell.addr d z.2) = true ∧
      (z.2 ≠ 0 ∨ (∃ i : Tip, Shell.perm z.1 i ≠ i) ∨ 2 ≤ d) := by
    simpa only [keyTest,Bool.and_eq_true,decide_eq_true_eq] using h
  obtain ⟨w,hw,hc,he⟩ := priced d hd z.1 z.2 hh.1
  by_cases hn : w = []
  · subst w
    have hc' : cWord ([] : List Shift) = Shell.perm z.1 := hc
    have he' : (0 : Edge) = z.2 := he
    have h2 : 2 ≤ d := by
      rcases hh.2 with h | ⟨i,hi⟩ | h
      · exact False.elim (h he'.symm)
      · exact False.elim (hi (congrFun hc'.symm i))
      · exact h
    refine ⟨[0,4],by decide,by simpa using h2,?_,?_⟩
    · have hf : ∀ i, cWord ([0,4] : List Shift) i = cWord [] i := by decide +kernel
      exact (funext hf).trans hc'
    · exact (by decide +kernel : eWord ([0,4] : List Shift) = 0).trans he'
  · exact ⟨w,hn,hw,hc,he⟩

def checkedBlock (side : Bool) (d : Nat) (hd : d < 12) (z : Key)
    (h : keyTest d z = true) : Block :=
  ⟨side,d,z,by
    obtain ⟨w,hn,hw,hc,he⟩ := checked_hit d hd z h
    exact ⟨w,hn,hw,by omega,hc,he⟩⟩

noncomputable def Block.word (b : Block) : List Shift := Classical.choose b.hit
theorem Block.spec (b : Block) :
    b.word ≠ [] ∧ b.word.length ≤ b.budget ∧
      cWord b.word = Shell.perm b.key.1 ∧ eWord b.word = b.key.2 :=
  ⟨(Classical.choose_spec b.hit).1, (Classical.choose_spec b.hit).2.1,
    (Classical.choose_spec b.hit).2.2.2.1, (Classical.choose_spec b.hit).2.2.2.2⟩

/-- At radius eleven the shell contains every labelled corner/trit key. -/
theorem keyTest_eleven (z : Key) : keyTest 11 z = true := by
  have h : ∀ e : Edge, (((2^81-1) <<< 891) : Nat).testBit (Shell.addr 11 e) = true := by
    decide +kernel
  have hr : (Shell.reach z.1).testBit (Shell.addr 11 z.2) = true := by
    rw [Shell.reach,Nat.testBit_or,Bool.or_eq_true]
    exact Or.inr (h z.2)
  simp only [keyTest,hr,decide_eq_true_eq,Bool.true_and]
  exact Or.inr (Or.inr (by decide))

theorem Block.short_spec (b : Block) : b.word.length ≤ 11 :=
  (Classical.choose_spec b.hit).2.2.1

def rawProfile (xs : List Raw) : List (Bool × Nat) :=
  xs.map (fun x => (x.1,x.2.val.length))
def profile (xs : List Block) : List (Bool × Nat) :=
  xs.map (fun x => (x.side,x.budget))

def cost (p : List (Bool × Nat)) : Nat := (p.map Prod.snd).sum

def alternating : List Bool → Prop
  | [] => True
  | [_] => True
  | a :: b :: xs => a ≠ b ∧ alternating (b :: xs)

/-- Head is all but the final block. Charges are supplied budgets;
    decoded words may use less than their allocated budget. -/
def longShort (k : Nat) (p : List (Bool × Nat)) : Prop :=
  8 ≤ p.length ∧ alternating (p.map Prod.fst) ∧
    ∃ h t, p = h ++ [t] ∧ 17 ≤ cost h ∧ t.2 ≤ 4 ∧ cost p ≤ k

def rawRun (s : State) : List Raw → State
  | [] => s
  | x :: xs => rawRun (perform s x.1 x.2.val) xs

noncomputable def planRun (s : State) : List Block → State
  | [] => s
  | b :: bs => planRun (perform s b.side b.word) bs

noncomputable def encode (r : Raw) : Block := by
  let w := r.2.val
  let h := Shell.represented Fto.HA.valid w
  let c := Classical.choose h
  have hc : cWord w = Shell.perm c := (Classical.choose_spec h).symm
  exact ⟨r.1,w.length,(c,eWord w),by
    obtain ⟨v,hv,hl,hd,hc',he⟩ := compact_word w r.2.property
    exact ⟨v,hv,hl,hd,hc'.trans hc,he⟩⟩

/-- Nonidentity labelled subgroup actions, matching priced run counting.
    A nonempty word can still be an identity action. -/
def nontrivial (b : Block) : Prop := Shell.perm b.key.1 ≠ id ∨ b.key.2 ≠ 0

theorem encode_nontrivial (r : Raw)
    (h : cWord r.2.val ≠ id ∨ eWord r.2.val ≠ 0) : nontrivial (encode r) := by
  have hc : Shell.perm (encode r).key.1 = cWord r.2.val := by
    change Shell.perm (Classical.choose (Shell.represented Fto.HA.valid r.2.val)) = _
    exact Classical.choose_spec (Shell.represented Fto.HA.valid r.2.val)
  change Shell.perm (encode r).key.1 ≠ id ∨ (encode r).key.2 ≠ 0
  rw [hc]
  exact h

/-- Exact labelled price, as opposed to the upper allocation in a block. -/
def tight (b : Block) : Prop := ∀ w : List Shift,
  cWord w = Shell.perm b.key.1 → eWord w = b.key.2 → b.budget ≤ w.length

def shortest (v : List Shift) : Prop := ∀ w : List Shift,
  cWord w = cWord v → eWord w = eWord v → v.length ≤ w.length

theorem tight_word (b : Block) (h : tight b) : b.word.length = b.budget :=
  Nat.le_antisymm (Block.spec b).2.1 (h _ (Block.spec b).2.2.1 (Block.spec b).2.2.2)

theorem encode_tight (r : Raw) (h : shortest r.2.val) : tight (encode r) := by
  intro w hc he
  have hk : Shell.perm (encode r).key.1 = cWord r.2.val := by
    change Shell.perm (Classical.choose (Shell.represented Fto.HA.valid r.2.val)) = _
    exact Classical.choose_spec (Shell.represented Fto.HA.valid r.2.val)
  change r.2.val.length ≤ w.length
  apply h w
  · exact hc.trans hk
  · exact he

theorem encode_profile (r : Raw) : (encode r).side = r.1 ∧
    (encode r).budget = r.2.val.length := ⟨rfl,rfl⟩

theorem encode_step {s : State} (hs : legal s) (r : Raw) :
    perform s (encode r).side (encode r).word = perform s r.1 r.2.val := by
  have hc : cWord (encode r).word = cWord r.2.val :=
    (Block.spec (encode r)).2.2.1.trans (Classical.choose_spec
      (Shell.represented Fto.HA.valid r.2.val))
  have he : eWord (encode r).word = eWord r.2.val := (Block.spec (encode r)).2.2.2
  change perform s r.1 (encode r).word = _
  cases hr : r.1 with
  | false => simpa only [perform,hr,Bool.false_eq_true, ↓reduceIte] using Algebra.sameRun hc he s
  | true =>
    simpa only [perform,hr, ↓reduceIte] using
      (same_run hc he s (Fto.Construct23.BOrbitKey.bounded_legal hs))

theorem encode_profiles (rs : List Raw) : profile (rs.map encode) = rawProfile rs := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    change ((encode r).side,(encode r).budget) :: profile (rs.map encode) =
      (r.1,r.2.val.length) :: rawProfile rs
    rw [(encode_profile r).1,(encode_profile r).2,ih]

theorem perform_legal {s : State} (hs : legal s) (side : Bool) (w : List Shift) :
    legal (perform s side w) := legal_run hs _

theorem encode_run (rs : List Raw) (s : State) (hs : legal s) :
    planRun s (rs.map encode) = rawRun s rs := by
  induction rs generalizing s with
  | nil => rfl
  | cons r rs ih =>
    change planRun (perform s (encode r).side (encode r).word) (rs.map encode) =
      rawRun (perform s r.1 r.2.val) rs
    rw [encode_step hs]
    exact ih _ (perform_legal hs _ _)

/-- Each plan has a concrete physical word costing at most its profile. -/
theorem plan_word (bs : List Block) (s : State) :
    ∃ w : List Move, w.length ≤ cost (profile bs) ∧ run s w = planRun s bs := by
  induction bs generalizing s with
  | nil => exact ⟨[],by decide,rfl⟩
  | cons b bs ih =>
    let p := b.word.map (if b.side then bmove else move)
    obtain ⟨w,hw,he⟩ := ih (perform s b.side b.word)
    refine ⟨p ++ w,?_,?_⟩
    · have hb := (Block.spec b).2.1
      change (p ++ w).length ≤ b.budget + cost (profile bs)
      simp only [List.length_append,p,List.length_map]
      omega
    · change run s (p ++ w) = planRun (perform s b.side b.word) bs
      rw [run_append]
      exact he

theorem plan_bound (bs : List Block) (k : Nat) (hk : cost (profile bs) ≤ k) :
    legal (planRun solved bs) ∧ within (planRun solved bs) k := by
  obtain ⟨w,hw,he⟩ := plan_word bs solved
  rw [← he]
  refine ⟨⟨w,rfl⟩,back w,?_,?_⟩
  · rw [back_length]
    omega
  · rw [Fto.Construct23.ArrivalUnion.undo]
    exact solved_goal

/-- Every physical route with the specified long head and short last
    run is represented, with exactly its original charged profile. The
    replacement may be cheaper. No count of distinct endpoints follows. -/
theorem covers (rs : List Raw) (k : Nat) (s : State) (hs : legal s)
    (hp : longShort k (rawProfile rs)) :
    ∃ bs : List Block, longShort k (profile bs) ∧ profile bs = rawProfile rs ∧
      planRun s bs = rawRun s rs := by
  refine ⟨rs.map encode,?_,encode_profiles rs,encode_run rs s hs⟩
  rw [encode_profiles]
  exact hp

/-- The same inclusion retains nonidentity action labels when the source
    runs are priced as nonidentity subgroup elements. -/
theorem nonidentity_covers (rs : List Raw) (k : Nat) (s : State) (hs : legal s)
    (hn : ∀ r ∈ rs, cWord r.2.val ≠ id ∨ eWord r.2.val ≠ 0)
    (hp : longShort k (rawProfile rs)) :
    ∃ bs : List Block, (∀ b ∈ bs, nontrivial b) ∧
      longShort k (profile bs) ∧ profile bs = rawProfile rs ∧
      planRun s bs = rawRun s rs := by
  refine ⟨rs.map encode,?_,?_,encode_profiles rs,encode_run rs s hs⟩
  · intro b hb
    obtain ⟨r,hr,rfl⟩ := List.mem_map.mp hb
    exact encode_nontrivial r (hn r hr)
  · rw [encode_profiles]
    exact hp

/-- When the source runs are individually shortest, the compressed
    certificates retain exact prices, including the head and tail split. -/
theorem tight_covers (rs : List Raw) (k : Nat) (s : State) (hs : legal s)
    (ht : ∀ r ∈ rs, shortest r.2.val) (hp : longShort k (rawProfile rs)) :
    ∃ bs : List Block, (∀ b ∈ bs, tight b) ∧
      longShort k (profile bs) ∧ profile bs = rawProfile rs ∧
      planRun s bs = rawRun s rs := by
  refine ⟨rs.map encode,?_,?_,encode_profiles rs,encode_run rs s hs⟩
  · intro b hb
    obtain ⟨r,hr,rfl⟩ := List.mem_map.mp hb
    exact encode_tight r (ht r hr)
  · rw [encode_profiles]
    exact hp

theorem certified (bs : List Block) (k : Nat) (hp : longShort k (profile bs)) :
    legal (planRun solved bs) ∧ within (planRun solved bs) k := by
  obtain ⟨_,_,h,t,he,_,_,hk⟩ := hp
  exact plan_bound bs k hk

noncomputable def Block.raw (b : Block) : Raw := (b.side, ⟨b.word,(Block.spec b).1⟩)

theorem decode_run (bs : List Block) (s : State) :
    rawRun s (bs.map Block.raw) = planRun s bs := by
  induction bs generalizing s with
  | nil => rfl
  | cons b bs ih => exact ih (perform s b.side b.word)

noncomputable def actualProfile (bs : List Block) : List (Bool × Nat) :=
  rawProfile (bs.map Block.raw)

theorem tight_profile (bs : List Block) (ht : ∀ b ∈ bs, tight b) :
    actualProfile bs = profile bs := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    have h := tight_word b (ht b (by simp))
    have hs := ih (fun c hc => ht c (by simp [hc]))
    change (b.side,b.word.length) :: actualProfile bs =
      (b.side,b.budget) :: profile bs
    rw [h,hs]

theorem tight_shortest (b : Block) (ht : tight b) : shortest b.word := by
  intro w hc he
  rw [tight_word b ht]
  exact ht w (hc.trans (Block.spec b).2.2.1) (he.trans (Block.spec b).2.2.2)

theorem tight_nontrivial (b : Block) (ht : tight b) : nontrivial b := by
  classical
  by_cases hc : Shell.perm b.key.1 = id
  · right
    intro he
    have hz := ht [] (show cWord [] = Shell.perm b.key.1 from hc.symm)
      (show eWord [] = b.key.2 from he.symm)
    have hw := tight_word b ht
    have hn := (Block.spec b).1
    have hlen : b.word.length = 0 := by
      simp only [List.length_nil] at hz
      omega
    exact hn (List.eq_nil_of_length_eq_zero hlen)
  · exact Or.inl hc

/-- Every predicate on charged profiles transfers exactly between
    individually shortest native runs and their full-key plans. This
    includes unions of complementary run languages. -/
theorem tight_language_for (P : List (Bool × Nat) → Prop)
    (s t : State) (hs : legal s) :
    (∃ bs : List Block, (∀ b ∈ bs, tight b) ∧ P (profile bs) ∧
      planRun s bs = t) ↔
    (∃ rs : List Raw, (∀ r ∈ rs, shortest r.2.val) ∧
      P (rawProfile rs) ∧ rawRun s rs = t) := by
  constructor
  · rintro ⟨bs,ht,hp,he⟩
    refine ⟨bs.map Block.raw,?_,?_,(decode_run bs s).trans he⟩
    · intro r hr
      obtain ⟨b,hb,rfl⟩ := List.mem_map.mp hr
      exact tight_shortest b (ht b hb)
    · change P (actualProfile bs)
      rw [tight_profile bs ht]
      exact hp
  · rintro ⟨rs,ht,hp,he⟩
    refine ⟨rs.map encode,?_,?_,(encode_run rs s hs).trans he⟩
    · intro b hb
      obtain ⟨r,hr,rfl⟩ := List.mem_map.mp hb
      exact encode_tight r (ht r hr)
    · rw [encode_profiles]
      exact hp

/-- Exact equality of the physical route languages for the joint
    long-head, short-tail condition. -/
theorem tight_language (k : Nat) (s t : State) (hs : legal s) :
    (∃ bs : List Block, (∀ b ∈ bs, tight b) ∧ longShort k (profile bs) ∧
      planRun s bs = t) ↔
    (∃ rs : List Raw, (∀ r ∈ rs, shortest r.2.val) ∧
      longShort k (rawProfile rs) ∧ rawRun s rs = t) :=
  tight_language_for (longShort k) s t hs

/-- Unions transfer without assuming disjointness of endpoint sets. -/
theorem tight_union (P Q : List (Bool × Nat) → Prop)
    (s t : State) (hs : legal s) :
    (∃ bs : List Block, (∀ b ∈ bs, tight b) ∧
      (P (profile bs) ∨ Q (profile bs)) ∧ planRun s bs = t) ↔
    ((∃ rs : List Raw, (∀ r ∈ rs, shortest r.2.val) ∧
        P (rawProfile rs) ∧ rawRun s rs = t) ∨
     (∃ rs : List Raw, (∀ r ∈ rs, shortest r.2.val) ∧
        Q (rawProfile rs) ∧ rawRun s rs = t)) := by
  rw [tight_language_for (fun p => P p ∨ Q p) s t hs]
  constructor
  · rintro ⟨rs,ht,h | h,he⟩
    · exact Or.inl ⟨rs,ht,h,he⟩
    · exact Or.inr ⟨rs,ht,h,he⟩
  · rintro (⟨rs,ht,h,he⟩ | ⟨rs,ht,h,he⟩)
    · exact ⟨rs,ht,Or.inl h,he⟩
    · exact ⟨rs,ht,Or.inr h,he⟩

theorem decode_price (bs : List Block) :
    cost (rawProfile (bs.map Block.raw)) ≤ cost (profile bs) ∧
    (rawProfile (bs.map Block.raw)).map Prod.fst = (profile bs).map Prod.fst := by
  induction bs with
  | nil => exact ⟨Nat.le_refl _,rfl⟩
  | cons b bs ih =>
    have hb := (Block.spec b).2.1
    change b.word.length + cost (rawProfile (bs.map Block.raw)) ≤
      b.budget + cost (profile bs) ∧
      b.side :: (rawProfile (bs.map Block.raw)).map Prod.fst =
        b.side :: (profile bs).map Prod.fst
    exact ⟨Nat.add_le_add hb ih.1, congrArg (List.cons b.side) ih.2⟩

abbrev Native := Bool × List Move
def onSide (b : Bool) (m : Move) : Prop := ∃ k : Shift, (if b then bmove else move) k = m
def nativeOK (r : Native) : Prop := r.2 ≠ [] ∧ ∀ m ∈ r.2, onSide r.1 m
def nativeProfile (rs : List Native) : List (Bool × Nat) := rs.map (fun r => (r.1,r.2.length))
def nativeRun (s : State) : List Native → State
  | [] => s
  | r :: rs => nativeRun (run s r.2) rs

theorem side_classification : (∀ m : Move, onSide true m ↔ onB m) ∧
    (∀ m : Move, onSide false m ↔ ¬ onB m) := by
  unfold onSide
  decide +kernel

private theorem lift_side (b : Bool) (w : List Move) (hw : ∀ m ∈ w, onSide b m) :
    ∃ v : List Shift, v.map (if b then bmove else move) = w := by
  induction w with
  | nil => exact ⟨[],rfl⟩
  | cons m w ih =>
    obtain ⟨k,hk⟩ := hw m (by simp)
    obtain ⟨v,hv⟩ := ih (fun j hj => hw j (by simp [hj]))
    exact ⟨k::v,by simp only [List.map_cons,hk,hv]⟩

/-- Lift native physical runs without changing their lengths or boundaries. -/
theorem lift_native (rs : List Native) (h : ∀ r ∈ rs, nativeOK r) (s : State) :
    ∃ xs : List Raw, rawProfile xs = nativeProfile rs ∧ rawRun s xs = nativeRun s rs := by
  induction rs generalizing s with
  | nil => exact ⟨[],rfl,rfl⟩
  | cons r rs ih =>
    obtain ⟨w,hw⟩ := lift_side r.1 r.2 (h r (by simp)).2
    have hn : w ≠ [] := by
      intro he
      rw [he] at hw
      exact (h r (by simp)).1 hw.symm
    obtain ⟨xs,hp,he⟩ := ih (fun a ha => h a (by simp [ha])) (run s r.2)
    refine ⟨(r.1,⟨w,hn⟩)::xs,?_,?_⟩
    · have hl : w.length = r.2.length := by simpa only [List.length_map] using congrArg List.length hw
      change (r.1,w.length) :: rawProfile xs = (r.1,r.2.length) :: nativeProfile rs
      rw [hl,hp]
    · change rawRun (perform s r.1 w) xs = nativeRun (run s r.2) rs
      unfold perform
      rw [hw]
      exact he

/-- Exact inclusion of the native eight-or-more-run language in the
    priced-key generator, with the same profile and physical endpoint. -/
theorem native_covers (rs : List Native) (hv : ∀ r ∈ rs, nativeOK r)
    (k : Nat) (s : State) (hs : legal s) (hp : longShort k (nativeProfile rs)) :
    ∃ bs : List Block, longShort k (profile bs) ∧ profile bs = nativeProfile rs ∧
      planRun s bs = nativeRun s rs := by
  obtain ⟨xs,hx,he⟩ := lift_native rs hv s
  obtain ⟨bs,hb,hp',hs'⟩ := covers xs k s hs (by rwa [hx])
  exact ⟨bs,hb,hp'.trans hx,hs'.trans he⟩

#print axioms tight_union
#print axioms tight_language_for
#print axioms tight_language
#print axioms tight_nontrivial
#print axioms tight_profile
#print axioms tight_covers
#print axioms nonidentity_covers
#print axioms keyTest_eleven
#print axioms compact_word
#print axioms checked_hit
#print axioms side_classification
#print axioms native_covers
#print axioms decode_price
#print axioms encode_step
#print axioms encode_run
#print axioms covers
#print axioms certified
end Fto.Construct23.LongHeadRunPlans
