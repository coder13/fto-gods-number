import Fto.AllShapes

namespace Fto.Physical.Captured
open Algebra Uniform Transposed Refinement

abbrev Pair := Colours × Fin 960
abbrev Rows := Fin 30 → Colours → UInt32

def hit (p : Plan) (rows : Rows) (a : Pair) : Bool :=
  (wordIntersection p (rows (wordOf a.2)) a.1).toNat.testBit (a.2.val % 32)

/-- An upper bound on the number of distinct active bits, excluding padding. -/
def AtMost (p : Plan) (rows : Rows) (n : Nat) : Prop :=
  ∀ xs : List Pair, xs.Nodup → (∀ a ∈ xs, balanced a.1 ∧ hit p rows a = true) →
    xs.length ≤ n

variable {t : Table} {p : Plan} {rows : Rows} {xs : List Pair}

/-- One way to certify the count by scanning balanced rows in transposed order.
Repeated rows are harmless for the upper bound. -/
theorem ofScan (ys : List Colours) (covers : ∀ y, balanced y → y ∈ ys) {n : Nat}
    (count : ((ys.flatMap fun y => (List.finRange 960).map fun j => (y,j)).filter
      (hit p rows)).length ≤ n) : AtMost p rows n := by
  intro zs nd ok
  apply Nat.le_trans (nd.length_le_of_subset _) count
  intro a ha
  obtain ⟨bal,h⟩ := ok a ha
  exact List.mem_filter.mpr ⟨List.mem_flatMap.mpr
    ⟨a.1,covers _ bal,List.mem_map.mpr ⟨a.2,List.mem_finRange _,rfl⟩⟩,h⟩

theorem exhaustive (nd : xs.Nodup)
    (checked : ∀ a ∈ xs, balanced a.1 ∧ hit p rows a = true)
    (count : AtMost p rows xs.length) {a : Pair}
    (bal : balanced a.1) (h : hit p rows a = true) : a ∈ xs := by
  apply Classical.byContradiction
  intro absent
  have bound := count (a :: xs) (List.nodup_cons.mpr ⟨absent,nd⟩) (by
    intro b hb
    rcases List.mem_cons.mp hb with rfl | tail
    · exact ⟨bal,h⟩
    · exact checked b tail)
  simp at bound
  omega

private theorem foldHit {α : Type} (ds : List α) (keep : α → Colours → Bool)
    (mask : α → Nat) (i : Nat) (z : Colours)
    (live : List Colours) (bits : Nat)
    (passes : z ∈ live → ∀ d ∈ ds, keep d z = true → (mask d).testBit i = true)
    (start : z ∈ live → bits.testBit i = true)
    (hz : z ∈ ds.foldl (fun ys d => ys.filter (keep d)) live) :
    z ∈ live ∧ (ds.foldl (fun b d => b &&& mask d) bits).testBit i = true := by
  induction ds generalizing live bits with
  | nil => exact ⟨hz,start hz⟩
  | cons d ds ih =>
    obtain ⟨mem,h⟩ := ih (live.filter (keep d)) (bits &&& mask d)
      (fun m q hq => passes (List.mem_filter.mp m).1 q (List.mem_cons_of_mem _ hq)) (by
        intro hz'
        obtain ⟨prev,k⟩ := List.mem_filter.mp hz'
        rw [Nat.testBit_and,start prev,passes prev d List.mem_cons_self k]
        rfl) hz
    exact ⟨(List.mem_filter.mp mem).1,h⟩

theorem sieveHit
    (valid : ∀ d ∈ p.more, ∃ k : Perm, k.val = gather p d)
    (bal : ∀ z ∈ t.failures, balanced z)
    (includeBit : ∀ y, balanced y → ∀ j, y ∘ (t.fixed j).inv ∈ t.failures →
      (rows (wordOf j) y).toNat.testBit (j.val % 32) = true)
    {j z} (hz : z ∈ sieve (exactTable t) p j) :
    balanced (z ∘ (t.fixed j).val) ∧ hit p rows (z ∘ (t.fixed j).val,j) = true := by
  let y := z ∘ (t.fixed j).val
  have both := foldHit p.more (fun d x => (exactTable t).marked (x ∘ relative p (t.fixed j) d))
    (fun d => (rows (wordOf j) (y ∘ gather p d)).toNat) (j.val % 32) z
    t.failures (rows (wordOf j) y).toNat ?_ ?_ hz
  · refine ⟨balancedPerm (bal z both.1) (t.fixed j),?_⟩
    change (wordIntersection p (rows (wordOf j)) y).toNat.testBit (j.val % 32) = true
    rw [wordEq]
    exact both.2
  · intro mem d hd h
    have hy := balancedPerm (bal z mem) (t.fixed j)
    obtain ⟨k,hk⟩ := valid d hd
    exact includeBit _ (hk ▸ balancedPerm hy k) j ((exactMarked t _).mp h)
  · intro h
    apply includeBit y (balancedPerm (bal z h) (t.fixed j)) j
    have eq : y ∘ (t.fixed j).inv = z := by
      funext i
      simp only [y,Function.comp_apply,Perm.cancel]
    rwa [eq]

theorem refined32 {state : Start} {norm : Normalizers}
    (cert : AllShapes.Certified t norm) (routes : AllShapes.Routes t p state norm)
    (valid : ∀ d ∈ p.more, ∃ k : Perm, k.val = gather p d)
    (bal : ∀ z ∈ t.failures, balanced z)
    (includeBit : ∀ y, balanced y → ∀ j, y ∘ (t.fixed j).inv ∈ t.failures →
      (rows (wordOf j) y).toNat.testBit (j.val % 32) = true)
    (nd : xs.Nodup) (checked : ∀ a ∈ xs, balanced a.1 ∧ hit p rows a = true)
    (count : AtMost p rows xs.length)
    {qs : List Route} {miss : Route → Colours → Nat}
    (proofs : ∀ q ∈ qs, Realizes state norm q ∧ Sound norm miss q)
    (fallback : ∀ y j, (y,j) ∈ xs → ∀ r (e : Lift),
      let k := t.fixed j
      let z := y ∘ k.inv
      let a := t.rotation r
      let s := state (input p k a z) (inverseCorner k a) e
      (remaining qs miss p k a z).testBit e.val = true → legal s → Mixed.transferred s) :
    ∀ x c e, legal (state x (t.cornerInv c) e) → within (state x (t.cornerInv c) e) 32 := by
  apply AllShapes.refined32 (t := exactTable t) cert routes proofs
  intro j z hz
  obtain ⟨hy,h⟩ := sieveHit valid bal includeBit hz
  have f := fallback _ j (exhaustive nd checked count (a := (z ∘ (t.fixed j).val,j)) hy h)
  have eq : (z ∘ (t.fixed j).val) ∘ (t.fixed j).inv = z := by
    funext i
    simp only [Function.comp_apply,Perm.cancel]
  dsimp only at f
  rwa [eq] at f

/-- For the 11-label family all captured pairs clear without fallback. -/
theorem uniformRefined32 {state : Start} {norm : Normalizers}
    (cert : Uniform.Covers t norm)
    (routes : ∀ d ∈ p.routes, ∀ x c e, legal (state x (t.cornerInv c) e) →
      Entrance norm (state x (t.cornerInv c) e) (x ∘ d ∘ t.cornerInv c))
    (valid : ∀ d ∈ p.more, ∃ k : Perm, k.val = gather p d)
    (bal : ∀ z ∈ t.failures, balanced z)
    (includeBit : ∀ y, balanced y → ∀ j, y ∘ (t.fixed j).inv ∈ t.failures →
      (rows (wordOf j) y).toNat.testBit (j.val % 32) = true)
    (nd : xs.Nodup) (checked : ∀ a ∈ xs, balanced a.1 ∧ hit p rows a = true)
    (count : AtMost p rows xs.length)
    {qs : List Route} {miss : Route → Colours → Nat}
    (proofs : ∀ q ∈ qs, Realizes state norm q ∧ Sound norm miss q)
    (zero : ∀ y j, (y,j) ∈ xs → ∀ r,
      remaining qs miss p (t.fixed j) (t.rotation r) (y ∘ (t.fixed j).inv) = 0) :
    ∀ x c e, legal (state x (t.cornerInv c) e) → within (state x (t.cornerInv c) e) 32 := by
  apply Refinement.refined32 (t := exactTable t) cert p state routes proofs
  intro j z hz
  obtain ⟨hy,h⟩ := sieveHit valid bal includeBit hz
  have f := zero _ j (exhaustive nd checked count (a := (z ∘ (t.fixed j).val,j)) hy h)
  have eq : (z ∘ (t.fixed j).val) ∘ (t.fixed j).inv = z := by
    funext i
    simp only [Function.comp_apply,Perm.cancel]
  rwa [eq] at f

end Fto.Physical.Captured
