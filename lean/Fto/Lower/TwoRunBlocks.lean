import Fto.Lower.BlockCompare
namespace Fto.Lower.TwoRunBlocks
open LegalCoordinates LegalEdges GlobalCheckerBBridge BlockLadder
open Algebra (Shift eWord ringSite tipSite offset)
open CornerLadder (tag distinguish)
open Fto.Fibre (sameCorners)
set_option maxHeartbeats 1000000

def Layer (s t : Position) := Reach s.val t.val ∧ row t.val = row s.val

theorem sym {s t : Position} (h : Layer s t) : Layer t s := by
  obtain ⟨⟨w,hw⟩,he⟩ := h
  exact ⟨⟨Algebra.back w,by rw [← hw,backB]⟩,he.symm⟩

theorem trans {s t u : Position} (h : Layer s t) (g : Layer t u) : Layer s u :=
  ⟨join h.1 g.1,g.2.trans h.2⟩

theorem unique {s t : Position} (h : Layer s t) (eq : sameCorners s.val t.val) : s = t := by
  obtain ⟨⟨w,hw⟩,he⟩ := h
  apply Subtype.ext
  funext j
  have gen : ∀ i, s.val (p i) = t.val (p i) := by
    intro i
    rcases Algebra.partition i with ⟨r,u,rfl⟩|⟨r,f,u,rfl⟩
    · have small : ∀ z, (CornerLadder.fst z).val < 24 ∧
            (CornerLadder.snd z).val < 24 := by decide +kernel
      have e : tag t.val (probe u) = tag s.val (probe u) :=
        Prod.ext (eq _ (small _).1).symm (eq _ (small _).2).symm
      rw [← hw,tags] at e
      have inj : ∀ a b, probe a = probe b → a = b := by decide +kernel
      have fixed := inj _ _ (distinguish s e)
      rw [← hw,tipBridge,fixed]
    · have g := ringRead s.val w f
      rw [hw] at g
      have sites : ∀ f j, site (atEdge (p (ringSite 0 f j))) = p (ringSite 0 f j) :=
        by decide +kernel
      have inj : ∀ f i j, atEdge (p (ringSite 0 f i)) = atEdge (p (ringSite 0 f j)) → i = j :=
        by decide +kernel
      have e : u = u + offset (eWord w) f := by
        apply inj f
        apply legal_injective s.property
        exact ((congrFun he _).symm.trans (by unfold row; rw [sites,sites,g 0 u]))
      exact (congrArg (fun k => s.val (p (ringSite r f k))) e).trans (g r u).symm
  simpa only [invol] using gen (p j)

theorem existsKey (s : Position) : ∃ z : Position, Layer s z ∧ sameCorners z.val solved := by
  have hs : legal solved := ⟨[],rfl⟩
  obtain ⟨w,ew,hw⟩ := prescribe s 0 (cornerRank solved hs)
  refine ⟨⟨run s.val (w.map bMove),legal_run s.property _⟩,⟨⟨w,rfl⟩,?_⟩,
    fun j hj => (hw j hj).trans (cornerRank_spec solved hs j hj).symm⟩
  have cover : ∀ i, ∃ f j, site i = p (ringSite 0 f j) := by decide +kernel
  funext i
  obtain ⟨f,j,g⟩ := cover i
  have e := ringRead s.val w f 0 j
  rw [ew] at e
  unfold row
  rw [g]
  exact e.trans (congrArg (fun k => s.val (p (ringSite 0 f k)))
    ((by decide +kernel : ∀ a b, b + offset 0 a = b) f j))

noncomputable def key (s : Position) := Classical.choose (existsKey s)

theorem key_iff (s t : Position) : key s = key t ↔ Layer s t := by
  have a : Layer s (key s) ∧ sameCorners (key s).val solved := Classical.choose_spec (existsKey s)
  have b : Layer t (key t) ∧ sameCorners (key t).val solved := Classical.choose_spec (existsKey t)
  constructor
  · intro h
    rw [h] at a
    exact trans a.1 (sym b.1)
  · intro h
    exact unique (trans (sym a.1) (trans h b.1)) (fun i hi => (a.2 i hi).trans (b.2 i hi).symm)

theorem recover {s t : Position} (h : key s = key t) (hc : sameCorners s.val t.val) : s = t :=
  unique ((key_iff s t).mp h) hc
abbrev Cell (s : Position) := {t : Position // key s = key t}

noncomputable def slot {s : Position} (t : Cell s) : Fin 11520 :=
  cornerRank t.val.val t.val.property

theorem slotInj (s : Position) : Function.Injective (@slot s) := by
  intro t u h
  apply Subtype.ext
  apply recover (t.property.symm.trans u.property)
  intro i hi
  have eq := cornerRank_spec _ t.val.property i hi
  unfold slot at h
  rw [h] at eq
  exact eq.trans (cornerRank_spec _ u.val.property i hi).symm

theorem slotOnto (s : Position) (i : Fin 11520) : ∃ t : Cell s, slot t = i := by
  obtain ⟨f,inj,rows,_⟩ := stage0 s
  let g : Fin 11520 → Cell s := fun j =>
    ⟨f j, (key_iff _ _).mpr ⟨(rows j).2,(rows j).1⟩⟩
  have hi : Function.Injective (fun j => slot (g j)) := by
    intro a b h
    exact inj (congrArg Subtype.val (slotInj s h))
  obtain ⟨j,hj⟩ := CornerLadder.onto _ hi i
  exact ⟨g j,hj⟩

theorem exactMask (s : Position) (seen : Cell s → Prop) :
    (∀ t, seen t) ↔ ∀ i : Fin 11520, ∃ t : Cell s, slot t = i ∧ seen t := by
  constructor
  · intro h i
    obtain ⟨t,ht⟩ := slotOnto s i
    exact ⟨t,ht,h t⟩
  · intro h t
    obtain ⟨u,e,hu⟩ := h (slot t)
    exact (slotInj s e) ▸ hu
-- Only normalized keys need scheduling. Offers may come from either
-- final side provided that the destination is assigned to this B cell.
theorem schedule (n : Nat) :
    upper n ↔ ∀ z : Position, sameCorners z.val solved →
      ∀ i : Fin 11520, ∃ t : Cell z, slot t = i ∧ within t.val.val n := by
  constructor
  · intro h z _
    exact (exactMask z (fun t => within t.val.val n)).mp (fun t => h _ t.val.property)
  · intro h x hx
    let s : Position := ⟨x,hx⟩
    have a : Layer s (key s) ∧ sameCorners (key s).val solved :=
      Classical.choose_spec (existsKey s)
    have all := (exactMask (key s) (fun t => within t.val.val n)).mpr (h (key s) a.2)
    exact all ⟨s,(key_iff _ _).mpr (sym a.1)⟩
#print axioms schedule
#print axioms exactMask
#print axioms key_iff
#print axioms recover
end Fto.Lower.TwoRunBlocks
