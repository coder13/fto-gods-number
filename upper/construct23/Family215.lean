import ParametricFamily
import CheckerSideSwap
import Fto.Lower.LegalEdges

/-! Physical cost linkage for the two-interruption family. The native
    orbit census is independent of this soundness theorem. -/
namespace Fto.Construct23.Family215
open Fto Fto.Construct23.CheckerSideSwap
open Fto.Lower.FamilyRewrite

def onA (m : Move) : Prop := ¬ onB m
instance (m : Move) : Decidable (onA m) := by unfold onA; infer_instance

/-- Noncommutation of labelled site actions, in the native move convention. -/
def noncommuting (b a : Move) : Prop :=
  ∃ i : Site, src b (src a i) ≠ src a (src b i)

/-- The short A prefix is supplied as a witness of A-cost ≤10.
    The final B word may be arbitrarily long. -/
def member (s : State) : Prop :=
  ∃ p : List Move, ∃ b a : Move, ∃ h : List Move,
    (∀ m ∈ p, onA m) ∧ p.length ≤ 10 ∧ onB b ∧ onA a ∧
      noncommuting b a ∧ (∀ m ∈ h, onB m) ∧
      s = run solved ((p ++ [b,a]) ++ h)

theorem bounded_run : ∀ (w : List Move) (s : State), bounded s → bounded (run s w) := by
  intro w
  induction w with
  | nil => exact fun _ hs => hs
  | cons m w ih => exact fun s hs => ih (step s m) (fun j => hs (src m j))

/-- The full physical B orbit equals its radius-11 ball. This is the
    normalization-independent diameter linkage. -/
theorem b_orbit_iff (s t : State) (hs : bounded s) :
    (∃ h : List Move, (∀ m ∈ h, onB m) ∧ run s h = t) ↔
      ∃ v : List Move, (∀ m ∈ v, onB m) ∧ v.length ≤ 11 ∧ run s v = t := by
  constructor
  · rintro ⟨h,hh,he⟩
    obtain ⟨v,hv,hc,eq⟩ := eleven_native h hh
    exact ⟨v,hv,hc,(eq s hs).trans he⟩
  · rintro ⟨v,hv,_,he⟩
    exact ⟨v,hv,he⟩

def BReach (s t : State) : Prop :=
  ∃ w : List Move, (∀ m ∈ w, onB m) ∧ run s w = t

private theorem inverse_onB : ∀ m, onB m → onB (inverse m) := by
  decide +kernel

theorem breaching_symm {s t : State} (h : BReach s t) : BReach t s := by
  obtain ⟨w,hw,he⟩ := h
  refine ⟨back w, ?_, ?_⟩
  · intro m hm
    obtain ⟨v,hv,rfl⟩ := List.mem_map.mp hm
    exact inverse_onB _ (hw _ (List.mem_reverse.mp hv))
  · rw [← he, cancel]

theorem breaching_trans {s t u : State} (h : BReach s t) (g : BReach t u) :
    BReach s u := by
  obtain ⟨w,hw,he⟩ := h
  obtain ⟨v,hv,hf⟩ := g
  refine ⟨w ++ v, ?_, ?_⟩
  · intro m hm
    exact (List.mem_append.mp hm).elim (hw m) (hv m)
  · rw [run_append, he, hf]

/-- A normalization is exact if it is invariant under each B move and its
    chosen representative is physically reachable by B. Both conditions
    concern the full state, not a projection of it. -/
theorem normalizer_iff {κ : Type} (norm : State → κ) (rep : κ → State)
    (invariant : ∀ s, legal s → ∀ m, onB m → norm (step s m) = norm s)
    (arrive : ∀ s, legal s → BReach s (rep (norm s)))
    {s t : State} (hs : legal s) (ht : legal t) :
    norm s = norm t ↔ BReach s t := by
  have word_inv : ∀ (w : List Move), (∀ m ∈ w, onB m) →
      ∀ x, legal x → norm (run x w) = norm x := by
    intro w
    induction w with
    | nil => exact fun _ _ _ => rfl
    | cons m w ih =>
      intro hw x hx
      exact (ih (fun j hj => hw j (by simp [hj])) (step x m)
        (legal_run hx [m])).trans (invariant x hx m (hw m (by simp)))
  constructor
  · intro eq
    have h := arrive s hs
    rw [eq] at h
    exact breaching_trans h (breaching_symm (arrive t ht))
  · rintro ⟨w,hw,he⟩
    exact (word_inv w hw s hs).symm.trans (congrArg norm he)

/-- The existing shell certificate realizes every corner-index / edge
    coordinate pair, including the pure-corner and pure-edge corrections.
    This is a logical witness theorem, not a native codec validation. -/
theorem all_pairs (c : Fto.Shell.Index) (e : Fto.Algebra.Edge) :
    ∃ w : List Fto.Algebra.Shift, w.length ≤ 11 ∧
      Fto.Algebra.cWord w = Fto.Shell.perm c ∧ Fto.Algebra.eWord w = e := by
  apply Fto.Shell.witness Fto.HA.valid 11 (by decide) c e
  rw [Fto.Shell.reach, Nat.testBit_or, Bool.or_eq_true]
  exact Or.inr ((by decide +kernel : ∀ e : Fto.Algebra.Edge,
    (((2^81-1) <<< 891) : Nat).testBit (Fto.Shell.addr 11 e) = true) e)

/-- On the fully labelled physical state, the corner permutation and
    four trits are a complete key for a checkerboard word. -/
def labelled : State := fun i => i.val

theorem labelled_key {u v : List Fto.Algebra.Shift} :
    run labelled (u.map Fto.Algebra.move) = run labelled (v.map Fto.Algebra.move) ↔
      Fto.Algebra.cWord u = Fto.Algebra.cWord v ∧
      Fto.Algebra.eWord u = Fto.Algebra.eWord v := by
  constructor
  · intro h
    have ti : ∀ i j : Fto.Algebra.Tip, Fto.Algebra.tipSite 0 i =
        Fto.Algebra.tipSite 0 j → i = j := by decide +kernel
    have ri : ∀ f : Fin 4, ∀ i j : Fin 3, Fto.Algebra.ringSite 0 f i =
        Fto.Algebra.ringSite 0 f j → i = j := by decide +kernel
    have oi : ∀ e d : Fto.Algebra.Edge,
        (∀ f, Fto.Algebra.offset e f = Fto.Algebra.offset d f) → e = d := by
      decide +kernel
    constructor
    · funext i
      apply ti
      have hh := congrFun h (Fto.Algebra.tipSite 0 i)
      simp only [Fto.Algebra.tips, labelled] at hh
      exact Fin.ext hh
    · apply oi
      intro f
      apply ri f
      have hh := congrFun h (Fto.Algebra.ringSite 0 f 0)
      simp only [Fto.Algebra.rings, labelled] at hh
      simpa using (Fin.ext hh)
  · rintro ⟨hc,he⟩
    exact Fto.Algebra.sameRun hc he labelled

def tipTag (s : State) (i : Fto.Algebra.Tip) :=
  (s (Fto.Algebra.tipSite 0 i), s (Fto.Algebra.tipSite 1 i))

/-- The two stickers identify the tip on every legal physical state. -/
theorem tipTag_injective {s : State} (hs : legal s) :
    Function.Injective (tipTag s) := by
  have start : Function.Injective (tipTag solved) := by
    intro i j h
    exact (by decide +kernel : ∀ i j : Fto.Algebra.Tip, tipTag solved i = tipTag solved j → i = j) i j h
  have closed : ∀ m : Move, ∀ i : Fto.Algebra.Tip,
      ∃ j : Fto.Algebra.Tip,
        src m (Fto.Algebra.tipSite 0 i) = Fto.Algebra.tipSite 0 j ∧
        src m (Fto.Algebra.tipSite 1 i) = Fto.Algebra.tipSite 1 j := by
    decide +kernel
  have inj : ∀ (m : Move) (i j : Fto.Algebra.Tip),
      src m (Fto.Algebra.tipSite 0 i) = src m (Fto.Algebra.tipSite 0 j) → i = j := by
    decide +kernel
  obtain ⟨w,hw⟩ := hs
  rw [← hw]
  suffices ∀ (w : List Move) (x : State), Function.Injective (tipTag x) →
      Function.Injective (tipTag (run x w)) from this w solved start
  intro w
  induction w with
  | nil => exact fun _ h => h
  | cons m w ih =>
    intro x hx
    apply ih (step x m)
    intro i j he
    obtain ⟨a,ha,hb⟩ := closed m i
    obtain ⟨b,hc,hd⟩ := closed m j
    simp only [tipTag, step, ha,hb,hc,hd] at he
    have hab : a = b := hx he
    exact inj m i j (by rw [ha,hc,hab])

/-- Checkerboard endpoint equality on any legal colored state is faithful:
    corners determine the tip permutation and the distinct physical edge
    labels determine the four trits. -/
theorem legal_key {s : State} (hs : legal s) {u v : List Fto.Algebra.Shift} :
    run s (u.map Fto.Algebra.move) = run s (v.map Fto.Algebra.move) ↔
      Fto.Algebra.cWord u = Fto.Algebra.cWord v ∧
      Fto.Algebra.eWord u = Fto.Algebra.eWord v := by
  constructor
  · intro h
    have oi : ∀ e d : Fto.Algebra.Edge,
        (∀ f, Fto.Algebra.offset e f = Fto.Algebra.offset d f) → e = d := by
      decide +kernel
    have ring_index : ∀ f : Fin 4, ∀ i : Fin 3,
        ∃ j : Fin 12, Fto.Lower.LegalEdges.site j = Fto.Algebra.ringSite 0 f i := by
      decide +kernel
    have edge_inj := Fto.Lower.LegalEdges.legal_injective hs
    constructor
    · funext i
      apply tipTag_injective hs
      apply Prod.ext
      · have q := congrFun h (Fto.Algebra.tipSite 0 i)
        simpa only [tipTag, Fto.Algebra.tips] using q
      · have q := congrFun h (Fto.Algebra.tipSite 1 i)
        simpa only [tipTag, Fto.Algebra.tips] using q
    · apply oi
      intro f
      have q := congrFun h (Fto.Algebra.ringSite 0 f 0)
      simp only [Fto.Algebra.rings] at q
      obtain ⟨i,hi⟩ := ring_index f (0 + Fto.Algebra.offset (Fto.Algebra.eWord u) f)
      obtain ⟨j,hj⟩ := ring_index f (0 + Fto.Algebra.offset (Fto.Algebra.eWord v) f)
      rw [← hi, ← hj] at q
      have hij : i = j := edge_inj q
      have hsite := hi.symm.trans ((congrArg Fto.Lower.LegalEdges.site hij).trans hj)
      have rinj : ∀ f : Fin 4, ∀ i j : Fin 3,
          Fto.Algebra.ringSite 0 f i = Fto.Algebra.ringSite 0 f j → i = j := by
        decide +kernel
      simpa using (rinj f _ _ hsite)
  · rintro ⟨hc,he⟩
    exact Fto.Algebra.sameRun hc he s

theorem orbit5_solved : Fto.Orbit.act 5 solved = solved := by
  funext i
  exact (by decide +kernel : ∀ j : Site, Fto.Orbit.act 5 solved j = solved j) i

theorem legal_orbit5 {s : State} (hs : legal s) : legal (Fto.Orbit.act 5 s) := by
  obtain ⟨w,rfl⟩ := hs
  refine ⟨w.map (Fto.Orbit.mv 5), ?_⟩
  calc
    _ = run (Fto.Orbit.act 5 solved) (w.map (Fto.Orbit.mv 5)) := by rw [orbit5_solved]
    _ = _ := (Fto.Orbit.equiv 5 solved w).symm

theorem bounded_legal {s : State} (hs : legal s) : bounded s := by
  obtain ⟨w,rfl⟩ := hs
  exact bounded_run w solved (by unfold bounded; decide +kernel)

/-- The same faithful pair key applies to the other checkerboard. -/
theorem b_legal_key {s : State} (hs : legal s) {u v : List Fto.Algebra.Shift} :
    run s (u.map bmove) = run s (v.map bmove) ↔
      Fto.Algebra.cWord u = Fto.Algebra.cWord v ∧
        Fto.Algebra.eWord u = Fto.Algebra.eWord v := by
  have bs := bounded_legal hs
  have ba := bounded_legal (legal_orbit5 hs)
  have bu : bounded (run (Fto.Orbit.act 5 s) (u.map Fto.Algebra.move)) :=
    bounded_run _ _ ba
  have bv : bounded (run (Fto.Orbit.act 5 s) (v.map Fto.Algebra.move)) :=
    bounded_run _ _ ba
  rw [← legal_key (legal_orbit5 hs)]
  constructor
  · intro h
    have hh := congrArg (Fto.Orbit.act 5) h
    rw [← transport s bs u, ← transport s bs v, act_twice _ bu, act_twice _ bv] at hh
    exact hh
  · intro h
    rw [← transport s bs u, ← transport s bs v, h]

/-- Independent tip and ring projections can be mixed in one actual
    checkerboard word, with the full 11-turn charge. This justifies a
    product of projected center orbits after matching native coordinates. -/
theorem mix_projections (u v : List Fto.Algebra.Shift) :
    ∃ w : List Fto.Algebra.Shift, w.length ≤ 11 ∧
      (∀ (s : State) r i,
        run s (w.map Fto.Algebra.move) (Fto.Algebra.tipSite r i) =
          run s (u.map Fto.Algebra.move) (Fto.Algebra.tipSite r i)) ∧
      (∀ (s : State) r f i,
        run s (w.map Fto.Algebra.move) (Fto.Algebra.ringSite r f i) =
          run s (v.map Fto.Algebra.move) (Fto.Algebra.ringSite r f i)) := by
  obtain ⟨c,hc⟩ := Fto.Shell.represented Fto.HA.valid u
  obtain ⟨w,hw,hc',he'⟩ := all_pairs c (Fto.Algebra.eWord v)
  refine ⟨w,hw,?_,?_⟩
  · intro s r i
    rw [Fto.Algebra.tips, Fto.Algebra.tips, hc', hc]
  · intro s r f i
    rw [Fto.Algebra.rings, Fto.Algebra.rings, he']

/-- Conjugate the mixed word to the native B side. -/
theorem mix_b (u v : List Fto.Algebra.Shift) :
    ∃ w : List Fto.Algebra.Shift, w.length ≤ 11 ∧
      Fto.Algebra.cWord w = Fto.Algebra.cWord u ∧
      Fto.Algebra.eWord w = Fto.Algebra.eWord v := by
  obtain ⟨c,hc⟩ := Fto.Shell.represented Fto.HA.valid u
  obtain ⟨w,hw,hc',he'⟩ := all_pairs c (Fto.Algebra.eWord v)
  exact ⟨w,hw,hc'.trans hc,he'⟩

private theorem b_site (m : Fto.Algebra.Shift) (i : Site) :
    src (bmove m) (Fto.Orbit.pos 5 i) = Fto.Orbit.pos 5 (src (Fto.Algebra.move m) i) := by
  have h : ∀ m : Fto.Algebra.Shift, ∀ i : Site,
      src (bmove m) (Fto.Orbit.pos 5 i) = Fto.Orbit.pos 5 (src (Fto.Algebra.move m) i) := by
    decide +kernel
  exact h m i

theorem b_read (s : State) (w : List Fto.Algebra.Shift) (i : Site) :
    run s (w.map bmove) (Fto.Orbit.pos 5 i) =
      run (fun j => s (Fto.Orbit.pos 5 j)) (w.map Fto.Algebra.move) i := by
  induction w generalizing s i with
  | nil => rfl
  | cons m w ih =>
    change run (step s (bmove m)) (w.map bmove) (Fto.Orbit.pos 5 i) =
      run (step (fun j => s (Fto.Orbit.pos 5 j)) (Fto.Algebra.move m))
        (w.map Fto.Algebra.move) i
    rw [ih]
    have h : (fun j => step s (bmove m) (Fto.Orbit.pos 5 j)) =
        step (fun j => s (Fto.Orbit.pos 5 j)) (Fto.Algebra.move m) :=
      funext (fun j => congrArg s (b_site m j))
    rw [h]

/-- The native side-0 and side-1 center projections can be varied
    independently under B. The site identifications are finite checks. -/
theorem b_mix_physical (u v : List Fto.Algebra.Shift) :
    ∃ w : List Fto.Algebra.Shift, w.length ≤ 11 ∧
      (∀ (s : State) i,
        run s (w.map bmove) (Fto.Orbit.pos 5 (Fto.Algebra.tipSite 2 i)) =
        run s (u.map bmove) (Fto.Orbit.pos 5 (Fto.Algebra.tipSite 2 i))) ∧
      (∀ (s : State) f i,
        run s (w.map bmove) (Fto.Orbit.pos 5 (Fto.Algebra.ringSite 1 f i)) =
        run s (v.map bmove) (Fto.Orbit.pos 5 (Fto.Algebra.ringSite 1 f i))) := by
  obtain ⟨w,hw,ht,hr⟩ := mix_projections u v
  refine ⟨w,hw,?_,?_⟩
  · intro s i
    rw [b_read,b_read]
    exact ht _ _ _
  · intro s f i
    rw [b_read,b_read]
    exact hr _ _ _ _

def side0 (i : Site) : Prop :=
  (36 ≤ i.val ∧ i.val < 45) ∨ (51 ≤ i.val ∧ i.val < 54)
def side1 (i : Site) : Prop :=
  (45 ≤ i.val ∧ i.val < 51) ∨ 54 ≤ i.val
instance (i : Site) : Decidable (side0 i) := by unfold side0; infer_instance
instance (i : Site) : Decidable (side1 i) := by unfold side1; infer_instance

theorem center_sides :
    (∀ i, side0 (Fto.Orbit.pos 5 (Fto.Algebra.tipSite 2 i))) ∧
    (∀ f i, side1 (Fto.Orbit.pos 5 (Fto.Algebra.ringSite 1 f i))) := by
  decide +kernel

theorem center_sides_onto :
    (∀ j, side0 j → ∃ i, Fto.Orbit.pos 5 (Fto.Algebra.tipSite 2 i) = j) ∧
    (∀ j, side1 j → ∃ f i, Fto.Orbit.pos 5 (Fto.Algebra.ringSite 1 f i) = j) := by
  decide +kernel

/-- All named center coordinates on each native side can be combined
    independently, with a single B word of cost at most 11. -/
theorem b_mix_centers (u v : List Fto.Algebra.Shift) :
    ∃ w : List Fto.Algebra.Shift, w.length ≤ 11 ∧
      (∀ (s : State) j, side0 j → run s (w.map bmove) j = run s (u.map bmove) j) ∧
      (∀ (s : State) j, side1 j → run s (w.map bmove) j = run s (v.map bmove) j) := by
  obtain ⟨w,hw,ha,hb⟩ := b_mix_physical u v
  refine ⟨w,hw,?_,?_⟩
  · intro s j hj
    obtain ⟨i,rfl⟩ := center_sides_onto.1 j hj
    exact ha s i
  · intro s j hj
    obtain ⟨f,i,rfl⟩ := center_sides_onto.2 j hj
    exact hb s f i

noncomputable def pairWord (p : Fto.Shell.Index × Fto.Algebra.Edge) :
    List Fto.Algebra.Shift := Classical.choose (all_pairs p.1 p.2)

theorem pairWord_spec (p : Fto.Shell.Index × Fto.Algebra.Edge) :
    (pairWord p).length ≤ 11 ∧ Fto.Algebra.cWord (pairWord p) = Fto.Shell.perm p.1 ∧
      Fto.Algebra.eWord (pairWord p) = p.2 :=
  Classical.choose_spec (all_pairs p.1 p.2)

noncomputable def orbitPoint (s : State) (p : Fto.Shell.Index × Fto.Algebra.Edge) : State :=
  run s ((pairWord p).map bmove)

theorem orbitPoint_equal {s : State} (hs : legal s)
    (p q : Fto.Shell.Index × Fto.Algebra.Edge) :
    orbitPoint s p = orbitPoint s q ↔
      Fto.Shell.perm p.1 = Fto.Shell.perm q.1 ∧ p.2 = q.2 := by
  unfold orbitPoint
  rw [b_legal_key hs, (pairWord_spec p).2.1, (pairWord_spec q).2.1,
    (pairWord_spec p).2.2, (pairWord_spec q).2.2]

theorem orbitPoint_range {s : State} (hs : legal s) (t : State) :
    (∃ p, orbitPoint s p = t) ↔ BReach s t := by
  constructor
  · rintro ⟨p,h⟩
    exact ⟨(pairWord p).map bmove, by
      intro m hm
      obtain ⟨k,_,rfl⟩ := List.mem_map.mp hm
      exact bmove_onB k, h⟩
  · rintro ⟨h,hh,he⟩
    obtain ⟨v,hv⟩ := lift_word h hh
    obtain ⟨c,hc⟩ := Fto.Shell.represented Fto.HA.valid v
    refine ⟨(c,Fto.Algebra.eWord v), ?_⟩
    change run s ((pairWord (c,Fto.Algebra.eWord v)).map bmove) = t
    rw [← he, ← hv]
    apply (b_legal_key hs).mpr
    exact ⟨((pairWord_spec _).2.1).trans hc, (pairWord_spec _).2.2⟩

/-- Distinct shell permutations give distinct physical endpoints. The
    injectivity premise is isolated from the physical transport proof. -/
theorem orbitPoint_injective {s : State} (hs : legal s)
    (hi : Function.Injective Fto.Shell.perm) : Function.Injective (orbitPoint s) := by
  intro p q h
  obtain ⟨hc,he⟩ := (orbitPoint_equal hs p q).mp h
  exact Prod.ext (hi hc) he

/-- The B diameter is charged once for the complete suffix. The middle
    two turns are charged individually. This does not depend on the
    native normalization or distinct-orbit count. -/
theorem covered_word (p : List Move) (b a : Move) (h : List Move)
    (hp : p.length ≤ 10) (hh : ∀ m ∈ h, onB m) :
    within (run solved ((p ++ [b,a]) ++ h)) 23 := by
  obtain ⟨v,_,hv,he⟩ := eleven_native h hh
  have hb : bounded solved := by unfold bounded; decide +kernel
  have eq : run solved ((p ++ [b,a]) ++ v) =
      run solved ((p ++ [b,a]) ++ h) := by
    simp only [run_append]
    rw [he _ (bounded_run [b,a] _ (bounded_run p _ hb))]
  refine ⟨back ((p ++ [b,a]) ++ v), ?_, ?_⟩
  · simp only [back, List.length_map, List.length_reverse, List.length_append,
      List.length_cons, List.length_nil]
    omega
  · rw [← eq, cancel]
    exact ⟨0, funext (by decide +kernel)⟩

theorem covered : ∀ s, member s → within s 23 := by
  rintro s ⟨p,b,a,h,_,hp,_,_,_,hh,rfl⟩
  exact covered_word p b a h hp hh

theorem member_legal {s : State} (h : member s) : legal s := by
  obtain ⟨p,b,a,v,_,_,_,_,_,_,rfl⟩ := h
  exact ⟨_,rfl⟩

/-- Every member has a short physical presentation using the same prefix
    and the same two middle turns. This does not imply unique anchors. -/
theorem short_presentation {s : State} (hs : member s) :
    ∃ p : List Move, ∃ b a : Move, ∃ h : List Move,
      (∀ m ∈ p, onA m) ∧ p.length ≤ 10 ∧ onB b ∧ onA a ∧ noncommuting b a ∧
      (∀ m ∈ h, onB m) ∧ h.length ≤ 11 ∧ s = run solved ((p ++ [b,a]) ++ h) := by
  obtain ⟨p,b,a,h,hp,hc,hb,ha,hn,hh,rfl⟩ := hs
  have hbnd : bounded (run solved (p ++ [b,a])) :=
    bounded_run _ _ (by unfold bounded; decide +kernel)
  obtain ⟨v,hv,hc',he⟩ := (b_orbit_iff _ _ hbnd).mp ⟨h,hh,rfl⟩
  refine ⟨p,b,a,v,hp,hc,hb,ha,hn,hv,hc',?_⟩
  simpa only [run_append] using he.symm

#print axioms b_mix_centers
#print axioms b_mix_physical
#print axioms center_sides
#print axioms mix_projections
#print axioms mix_b
#print axioms orbitPoint_injective
#print axioms orbitPoint_range
#print axioms b_legal_key
#print axioms legal_key
#print axioms labelled_key
#print axioms all_pairs
#print axioms normalizer_iff
#print axioms b_orbit_iff
#print axioms short_presentation
#print axioms covered
end Fto.Construct23.Family215
