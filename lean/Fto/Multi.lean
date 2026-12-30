import Fto.Coverage
import Fto.Pair

/- Intersect conservative miss masks in the native H_A coordinates.
   An anchor is a displacement from the base and a permitted radius. The
   translated masks come from Pair.net, so no external relative-permutation
   or distance table has to be trusted. -/
namespace Fto.Multi
open Algebra Shell Coverage
abbrev Coord := Index × Edge

/-- The native 60-site state specified by a corner row and four trits,
    described without choosing any spelling of that displacement. -/
def AtShift (s : State) (p : Coord) (t : State) : Prop :=
  (∀ r i, t (tipSite r i) = s (tipSite r (perm p.1 i))) ∧
  (∀ r f i, t (ringSite r f i) = s (ringSite r f (i + offset p.2 f)))

theorem realizes (s : State) (p : Coord) (w : Block)
    (hc : cWord w = perm p.1) (he : eWord w = p.2) :
    AtShift s p (run s (turns w)) := by
  constructor
  · intro r i
    rw [turns,tips,hc]
  · intro r f i
    rw [turns,rings,he]

theorem unique {s t u : State} {p : Coord} (ht : AtShift s p t) (hu : AtShift s p u) :
    t = u := by
  funext j
  rcases partition j with ⟨r,i,rfl⟩ | ⟨r,f,i,rfl⟩
  · exact (ht.1 r i).trans (hu.1 r i).symm
  · exact (ht.2 r f i).trans (hu.2 r f i).symm

def Valid (s : State) (db : List Pair.Ball) : Prop :=
  ∀ a ∈ db, ∃ n, within (run s (turns a.1)) n ∧ a.2.val + n ≤ 22

def miss (a : Pair.Ball) (c : Index) : Nat :=
  (2^81-1) ^^^ ((Pair.net c a.1 >>> (81*a.2.val)) % 2^81)

def intersection (c : Index) : List Pair.Ball → Nat
  | [] => 2^81-1
  | a :: more => miss a c &&& intersection c more

theorem missBit (a : Pair.Ball) (c : Index) (e : Edge) :
    (miss a c).testBit e.val = true ↔
      (Pair.net c a.1).testBit (addr a.2.val e) = false := by
  rw [miss,Nat.testBit_xor,Nat.testBit_two_pow_sub_one,Nat.testBit_mod_two_pow,
    Nat.testBit_shiftRight,addr]
  simp [e.isLt]

theorem intersectionBit (db : List Pair.Ball) (c : Index) (e : Edge) :
    (intersection c db).testBit e.val = true ↔
      ∀ a ∈ db, (Pair.net c a.1).testBit (addr a.2.val e) = false := by
  induction db with
  | nil => rw [intersection,Nat.testBit_two_pow_sub_one]; simp [e.isLt]
  | cons a more ih =>
    simp only [intersection,Nat.testBit_and,Bool.and_eq_true,missBit,ih,
      List.forall_mem_cons]

variable {s t : State} {db : List Pair.Ball}

/-- Any counterexample at a specified displacement must survive the mask
    intersection, even if only some of the available anchors were used. -/
theorem necessary (ok : Valid s db) {p : Coord} (ht : AtShift s p t)
    (bad : ¬within t 22) : (intersection p.1 db).testBit p.2.val = true := by
  apply (intersectionBit db p.1 p.2).mpr
  intro a ha
  cases hit : (Pair.net p.1 a.1).testBit (addr a.2.val p.2) with
  | false => rfl
  | true =>
    obtain ⟨n,hn,hcost⟩ := ok a ha
    obtain ⟨w,hl,hc,he⟩ := Pair.fromBall HA.valid a.1 p.1 a.2 p.2 hit
    have eq := unique ht (realizes s p (a.1 ++ w) hc he)
    rw [turns,List.map_append,run_append] at eq
    apply False.elim
    apply bad
    rw [eq]
    exact weaken (via _ hn w (k := a.2.val) ⟨w,hl,rfl,rfl⟩) (by omega)

/-- Without a short base, scan the rows of any one chosen anchor. A row
    with no missing bits needs no further work. On the other rows only
    the surviving trits require a separate certificate. -/
theorem scan {u v : Word} (h : Cursor.sameOrbit u v) (ok : Valid (run solved u) db)
    {first : Pair.Ball} (hf : first ∈ db)
    (direct : ∀ c, miss first c ≠ 0 → ∀ e : Edge,
      (intersection c db).testBit e.val = true →
      ∀ t, AtShift (run solved u) (c,e) t → within t 22) :
    within (run solved v) 22 := by
  obtain ⟨w,_,eq⟩ := (Cursor.orbit u v).mpr h
  rw [← eq,run_append]
  obtain ⟨c,hc⟩ := represented HA.valid w
  have ht := realizes (run solved u) (c,eWord w) w hc.symm rfl
  apply Classical.byContradiction
  intro bad
  have bit := necessary ok ht bad
  have head := (missBit first c (eWord w)).mpr ((intersectionBit db c _).mp bit first hf)
  have nonzero : miss first c ≠ 0 := by
    intro hz
    simp [hz] at head
  exact bad (direct c nonzero _ bit _ ht)

/-- A computable row check. Each bit of extra c is a separate obligation,
    so the checker may accept any overestimate of the unresolved shifts. -/
def rowOK (first : Pair.Ball) (db : List Pair.Ball) (extra : Index → Nat) (c : Index) :=
  miss first c == 0 || (intersection c db &&& extra c == intersection c db)

theorem masked {u v : Word} (h : Cursor.sameOrbit u v) (ok : Valid (run solved u) db)
    {first : Pair.Ball} (hf : first ∈ db) {extra : Index → Nat}
    (rows : ∀ c, rowOK first db extra c = true)
    (direct : ∀ c (e : Edge), (extra c).testBit e.val = true →
      ∀ t, AtShift (run solved u) (c,e) t → within t 22) :
    within (run solved v) 22 := by
  apply scan h ok hf
  intro c hn e hb
  have row := rows c
  rw [rowOK,Bool.or_eq_true,beq_iff_eq,beq_iff_eq] at row
  have bit := congrArg (fun n : Nat => n.testBit e.val) (row.resolve_left hn)
  simp only [Nat.testBit_and,hb,Bool.true_and] at bit
  exact direct c e bit

/-- A 12-move solution at the base restricts all further checks to two
    rows, with six trit offsets in one row and twenty-six in the other. -/
def remaining (db : List Pair.Ball) : List Coord :=
  tails.filter fun p => (intersection p.1 db).testBit p.2.val

theorem survivor (base : within s 12) (ok : Valid s db) (w : Block)
    (bad : ¬within (run s (turns w)) 22) :
    ∃ p ∈ remaining db, AtShift s p (run s (turns w)) := by
  obtain ⟨p,hp,hc,he⟩ := (HA.sparseAnchor s base w).resolve_right bad
  have ht := realizes s p w hc he
  exact ⟨p,List.mem_filter.mpr ⟨hp,necessary ok ht bad⟩,ht⟩

/-- Apply the masks to the orbit specified by the native B key and rings.
    Only survivors need individual solutions. -/
theorem orbit {u v : Word} (h : Cursor.sameOrbit u v) (hu : u.length ≤ 12)
    (ok : Valid (run solved u) db)
    (direct : ∀ p ∈ remaining db, ∀ t, AtShift (run solved u) p t → within t 22) :
    within (run solved v) 22 := by
  obtain ⟨w,_,eq⟩ := (Cursor.orbit u v).mpr h
  rw [← eq,run_append]
  apply Classical.byContradiction
  intro bad
  obtain ⟨p,hp,ht⟩ := survivor (Cursor.solve u hu) ok w bad
  exact bad (direct p hp _ ht)

/-- Concrete mixed-cost cover. From a 12-turn base, the other two
    displacements use native move numbers [13,2,13] and [0,1,0,1]. -/
def trio : List Pair.Ball := [([7,2,7],8),([0,1,0,1],8)]

set_option maxRecDepth 8192 in
set_option maxHeartbeats 4000000 in
theorem trioCheck : (remaining [([7,2,7],8)]).length = 11 ∧
    (remaining [([0,1,0,1],8)]).length = 11 ∧ remaining trio = [] := by
  decide +kernel

theorem threeAnchors {u v : Word} (h : Cursor.sameOrbit u v) (hu : u.length ≤ 12)
    (left : within (run (run solved u) [13,2,13]) 14)
    (right : within (run (run solved u) [0,1,0,1]) 14) :
    within (run solved v) 22 := by
  apply orbit (db := trio) h hu
  · intro a ha
    simp only [trio,List.mem_cons,List.not_mem_nil,or_false] at ha
    rcases ha with rfl|rfl
    · exact ⟨14,left,by decide⟩
    · exact ⟨14,right,by decide⟩
  · rw [trioCheck.2.2]
    simp

end Fto.Multi
