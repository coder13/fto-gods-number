import Fto.Lower.BlockSchedule

namespace Fto.Lower.BlockLadder
open LegalCoordinates GlobalCheckerBBridge
open Algebra (Shift Edge eWord cWord tipSite ringSite offset)
open CornerLadder (Tip tag distinguish)

/-- The corner choice and four edge offsets may be prescribed independently. -/
theorem prescribe (s : Position) (a : Edge) (k : Fin 11520) :
    ∃ w : List Shift, eWord w = a ∧
      Fto.Fibre.sameCorners (run s.val (w.map bMove)) (Fto.Fibre.corner k) := by
  let x := fun n : Fin 933120 => (⟨n.val / 11520,by omega⟩ : Fin 81)
  let y := fun n : Fin 933120 => (⟨n.val % 11520,by omega⟩ : Fin 11520)
  let f := fun n => number (family s (x n) (y n))
  have inj : Function.Injective f := by
    intro i j eq
    obtain ⟨u,v⟩ := familyInj s (i:=x i) (j:=x j) (a:=y i) (b:=y j) (numberInj s eq)
    have l := congrArg Fin.val u
    have r := congrArg Fin.val v
    dsimp only [x,y] at l r
    apply Fin.ext
    omega
  obtain ⟨n,h⟩ := CornerLadder.onto f inj ⟨a.val*11520+k.val,by omega⟩
  let t := family s (x n) (y n)
  have v : (number t).val = a.val*11520+k.val := congrArg Fin.val h
  dsimp only [number] at v
  have e : cornerRank t.val.val t.val.property = k := by apply Fin.ext; omega
  refine ⟨Classical.choose t.property,by apply Fin.ext; omega,?_⟩
  rw [Classical.choose_spec t.property,← e]
  exact cornerRank_spec _ _

def linked (s t : State) (i j : Tip) :=
  tag t (probe i) = tag s (probe j) ∧ t (p (tipSite 2 i)) = s (p (tipSite 2 j))

def ring (s t : State) (f : Fin 4) (a : Fin 3) :=
  ∀ r : Fin 2, ∀ i : Fin 3, t (p (ringSite r f i)) = s (p (ringSite r f (i+a)))

def compatible (s t : State) :=
  (∀ f, ∃ a, ring s t f a) ∧ (∀ i, ∃ j, linked s t i j)

instance (s t f a) : Decidable (ring s t f a) := by unfold ring; infer_instance
instance (s t i j) : Decidable (linked s t i j) := by unfold linked; infer_instance
instance (s t) : Decidable (compatible s t) := by unfold compatible; infer_instance

theorem ringRead (s : State) (w : List Shift) (f : Fin 4) :
    ring s (run s (w.map bMove)) f (offset (eWord w) f) := by
  intro r i
  rw [bridge,Algebra.rings]
  rfl

theorem offsets (s t : State) (h : ∀ f, ∃ a, ring s t f a) :
    ∃ e : Edge, ∀ f, ring s t f (offset e f) := by
  obtain ⟨a,ha⟩ := h 0
  obtain ⟨b,hb⟩ := h 1
  obtain ⟨c,hc⟩ := h 2
  obtain ⟨d,hd⟩ := h 3
  let pack := fun a b c d : Fin 3 => Fin.ofNat 81 (a.val+3*b.val+9*c.val+27*d.val)
  have all : ∀ a b c d, offset (pack a b c d) 0 = a ∧ offset (pack a b c d) 1 = b ∧
      offset (pack a b c d) 2 = c ∧ offset (pack a b c d) 3 = d := by decide +kernel
  obtain ⟨e0,e1,e2,e3⟩ := all a b c d
  refine ⟨pack a b c d,?_⟩
  intro f
  have cases : f = 0 ∨ f = 1 ∨ f = 2 ∨ f = 3 := by omega
  rcases cases with rfl|rfl|rfl|rfl
  · rwa [e0]
  · rwa [e1]
  · rwa [e2]
  · rwa [e3]
end Fto.Lower.BlockLadder

namespace Fto.Lower.BlockLadder
open LegalCoordinates GlobalCheckerBBridge
open Algebra (Shift Edge eWord cWord tipSite ringSite offset)
open CornerLadder (Tip tag distinguish)

theorem compatible_iff (s t : Position) : compatible s.val t.val ↔ Reach s.val t.val := by
  constructor
  · rintro ⟨hr,ht⟩
    obtain ⟨e,he⟩ := offsets _ _ hr
    obtain ⟨w,ew,hw⟩ := prescribe s e (cornerRank t.val t.property)
    have eq : Fto.Fibre.sameCorners (run s.val (w.map bMove)) t.val :=
      fun j hj => (hw j hj).trans (cornerRank_spec _ t.property j hj).symm
    refine ⟨w,?_⟩
    funext j
    have gen : ∀ i, run s.val (w.map bMove) (p i) = t.val (p i) := by
      intro i
      rcases Algebra.partition i with ⟨r,u,rfl⟩|⟨r,f,u,rfl⟩
      · by_cases a : r = 2
        · subst r
          obtain ⟨v,hv,hc⟩ := ht u
          have small : ∀ z, (CornerLadder.fst z).val < 24 ∧
              (CornerLadder.snd z).val < 24 := by decide +kernel
          have tagEq : tag (run s.val (w.map bMove)) (probe u) = tag t.val (probe u) :=
            Prod.ext (eq _ (small _).1) (eq _ (small _).2)
          rw [tags] at tagEq
          have inj : ∀ x y, probe x = probe y → x = y := by decide +kernel
          have same := inj _ _ (distinguish s (tagEq.trans hv))
          rw [tipBridge,same,hc]
        · have small : ∀ r : Fin 3, r ≠ 2 → ∀ u, (p (tipSite r u)).val < 24 := by decide +kernel
          exact eq _ (small r a u)
      · have h := ringRead s.val w f r u
        rw [ew] at h
        exact h.trans (he f r u).symm
    simpa only [invol] using gen (p j)
  · rintro ⟨w,h⟩
    rw [← h]
    exact ⟨fun f => ⟨_,ringRead _ w f⟩,fun i => ⟨_,tags _ w i,tipBridge _ w 2 i⟩⟩

def matchesBlock (s t : State) : Bool :=
  (List.finRange 12).any fun r => decide (compatible s (NativeRotation.image r t))

theorem matches_iff (s t : Position) :
    matchesBlock s.val t.val = true ↔ GlobalCheckerOrbit.block s.val t.val := by
  simp only [matchesBlock,List.any_eq_true,List.mem_finRange,true_and,decide_eq_true_eq]
  constructor
  · rintro ⟨r,h⟩
    obtain ⟨w,hw⟩ := (compatible_iff s (RotationPopulation.rotate r t)).mp h
    refine ⟨w,NativeRotation.inv r,?_⟩
    rw [hw]
    exact (NativeRotation.roundTrip r t.val).symm
  · rintro ⟨w,r,h⟩
    refine ⟨NativeRotation.inv r,(compatible_iff s (RotationPopulation.rotate _ t)).mpr ⟨w,?_⟩⟩
    change _ = NativeRotation.image _ t.val
    rw [h]
    exact (NativeRotation.roundTrip r _).symm

#print axioms compatible_iff
#print axioms matches_iff
end Fto.Lower.BlockLadder
