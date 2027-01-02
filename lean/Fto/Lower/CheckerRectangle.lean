import Fto.Lower.StripeFingerprint
import Fto.Lower.GlobalCheckerSwap
namespace Fto.Lower.CheckerRectangle
open LegalCoordinates LegalEdges GlobalCheckerBBridge BlockLadder
open Algebra (Shift Edge eWord cWord tipSite ringSite offset move)
open GlobalCheckerOrbit (block)

def mark (s : State) (i : Algebra.Tip) :=
  (s (tipSite 2 i),s (tipSite 2 (Algebra.flip i)))

theorem markRun (s : State) (w : List Shift) (i : Algebra.Tip) :
    mark (run s (w.map move)) i = mark s (cWord w i) := by
  simp only [mark,Algebra.tips,Algebra.c_flip]

theorem held {s t : Position} (eq : row t.val = row s.val)
    (b : block s.val t.val) : ∀ i, mark s.val i = mark t.val i := by
  obtain ⟨w,r,h⟩ := b
  have z := fixedRot eq w r h
  subst r
  have v : run s.val (w.map bMove) = t.val := by
    funext j
    exact (congrArg (run s.val (w.map bMove)) (GlobalCheckerOrbit.rotZero j).symm).trans
      (congrFun h.symm j)
  have fixed : ∀ f u, s.val (p (ringSite 1 f u)) = t.val (p (ringSite 1 f u)) := by
    intro f u
    have g := ringRead s.val w f
    rw [v] at g
    have sites : ∀ f j, site (atEdge (p (ringSite 0 f j))) = p (ringSite 0 f j) :=
      by decide +kernel
    have inj : ∀ f i j, atEdge (p (ringSite 0 f i)) = atEdge (p (ringSite 0 f j)) → i = j :=
      by decide +kernel
    have e : u = u + offset (eWord w) f := by
      apply inj f
      apply legal_injective s.property
      exact ((congrFun eq _).symm.trans (by unfold row; rw [sites,sites,g 0 u]))
    exact (congrArg (fun k => s.val (p (ringSite 1 f k))) e).trans (g 1 u).symm
  have cover : ∀ i, ∃ f j, tipSite 2 i = p (ringSite 1 f j) := by decide +kernel
  have val (i) : s.val (tipSite 2 i) = t.val (tipSite 2 i) := by
    obtain ⟨f,j,g⟩ := cover i
    rw [g,fixed]
  intro i
  exact Prod.ext (val _) (val _)

theorem rowSame (s : State) {w v : List Shift} (h : eWord w = eWord v) :
    row (run s (w.map move)) = row (run s (v.map move)) := by
  have cover : ∀ i, ∃ f j, site i = ringSite 0 f j := by decide +kernel
  funext i
  obtain ⟨f,j,g⟩ := cover i
  unfold row
  rw [g,Algebra.rings,Algebra.rings,h]

abbrev Corner := Fin 11520

theorem choices (a : Edge) : ∃ w : Corner → List Shift,
    (∀ i, eWord (w i) = a) ∧ Function.Injective (fun i => cWord (w i)) := by
  let s : Position := ⟨solved,⟨[],rfl⟩⟩
  let w := fun k => Classical.choose (prescribe s a k)
  have h := fun k => Classical.choose_spec (prescribe s a k)
  refine ⟨w,fun i => (h i).1,?_⟩
  intro i j eq
  obtain ⟨u,_,hu⟩ := CornerLadder.everyCorner s i
  obtain ⟨v,_,hv⟩ := CornerLadder.everyCorner s j
  have e := sameB (u:=w i) (v:=w j) eq ((h i).1.trans (h j).1.symm) s.val
  rw [← hu,← hv]
  apply ExitMenu.Palettes.corner_eq
  intro x hx
  have l := cornerRank_spec _ u.property x hx
  have r := cornerRank_spec _ v.property x hx
  rw [hu] at l
  rw [hv] at r
  exact l.trans (((h i).2 x hx).symm.trans ((congrFun e x).trans (((h j).2 x hx).trans r.symm)))

#print axioms choices
#print axioms held
end Fto.Lower.CheckerRectangle

namespace Fto.Lower.CheckerRectangle
open LegalCoordinates LegalEdges GlobalCheckerBBridge BlockLadder GlobalCheckerSwap
open Algebra (Shift Edge eWord cWord move)
open BlockRelabel (signature signatureRow preserved)
open RegionMass (Sound HasMass)

theorem allA (s : State) (h : within s 1) (w : List Shift) :
    within (run s (w.map move)) 12 := by
  have a := swapWithin h
  have b : within (step (swap s) (bMove 0)) 2 :=
    prepend (u:=[inverse (bMove 0)]) (n:=1)
      (by change within (step (step (swap s) (bMove 0)) (inverse (bMove 0))) 1
          rwa [undo_step]) (by decide)
  have g := (swapBWithin (swap s) w 12).mpr (adjacent _ 0 w (weaken a (by decide : 1 ≤ 2)) b)
  rwa [swapUndo] at g

def edgeKey (s : State) (a : Edge) := signature (run s ((path a).map move))

def Entry (s : Position) (a : Edge) (t : Position) :=
  ∃ w : List Shift, eWord w = a ∧ run s.val (w.map move) = t.val

theorem rectangleBudget (s : Position) (uniq : Function.Injective (mark s.val))
    (a : Edge) (budget : ∀ w : List Shift, eWord w = a → within (run s.val (w.map move)) 12) : ∃ l : List Position, l.length = 11520 ∧ l.Pairwise apart ∧
      (∀ t, t ∈ l ↔ Entry s a t) ∧
      ∀ t ∈ l, signature t.val = edgeKey s.val a ∧ Sound (region t) 23 := by
  obtain ⟨w,hw,inj⟩ := choices a
  let t := fun i => (⟨_,legal_run s.property ((w i).map move)⟩ : Position)
  refine ⟨(List.finRange 11520).map t,by simp,?_,?_,?_⟩
  · apply List.pairwise_map.mpr
    apply (List.nodup_finRange _).imp
    intro i j ne b
    have same := held (s:=t i) (t:=t j) (rowSame s.val ((hw j).trans (hw i).symm)) b
    apply ne
    apply inj
    funext k
    apply uniq
    rw [← markRun,← markRun]
    exact same k
  · intro u
    constructor
    · intro h
      obtain ⟨i,_,rfl⟩ := List.mem_map.mp h
      exact ⟨w i,hw i,rfl⟩
    · rintro ⟨v,hv,eq⟩
      let b := fun r : List Shift => (⟨run solved (r.map bMove),⟨_,rfl⟩⟩ : Position)
      let k := fun r => cornerRank (b r).val (b r).property
      have align (r q : List Shift) (e : k r = k q) : cWord r = cWord q := by
        have same : Fto.Fibre.sameCorners (b r).val (b q).val := by
          intro p hp
          have g := cornerRank_spec _ (b r).property p hp
          unfold k at e
          rw [e] at g
          exact g.trans (cornerRank_spec _ (b q).property p hp).symm
        funext j
        have pinj : ∀ i j, probe i = probe j → i = j := by decide +kernel
        apply pinj
        apply CornerLadder.distinguish (⟨solved,⟨[],rfl⟩⟩ : Position)
        change CornerLadder.tag solved _ = CornerLadder.tag solved _
        rw [← tags,← tags]
        have lt : ∀ j, (CornerLadder.fst j).val < 24 ∧ (CornerLadder.snd j).val < 24 := by decide +kernel
        exact Prod.ext (same _ (lt _).1) (same _ (lt _).2)
      obtain ⟨i,hi⟩ := CornerLadder.onto (fun i => k (w i))
        (fun i j e => inj (align _ _ e)) (k v)
      exact List.mem_map.mpr ⟨i,List.mem_finRange _,
        Subtype.ext ((Algebra.sameRun (align _ _ hi) ((hw i).trans hv.symm) s.val).trans eq)⟩
  · intro u hu
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp hu
    have pathEq : ∀ e, eWord (path e) = e := by decide +kernel
    exact ⟨signatureRow (rowSame s.val ((hw i).trans (pathEq a).symm)),
      short (budget _ (hw i))⟩

theorem rectangle (s : Position) (h : within s.val 1) (uniq : Function.Injective (mark s.val))
    (a : Edge) : ∃ l : List Position, l.length = 11520 ∧ l.Pairwise apart ∧
      (∀ t, t ∈ l ↔ Entry s a t) ∧
      ∀ t ∈ l, signature t.val = edgeKey s.val a ∧ Sound (region t) 23 :=
  rectangleBudget s uniq a (fun w _ => allA _ h w)

#print axioms rectangle
end Fto.Lower.CheckerRectangle
