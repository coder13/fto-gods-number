import Fto.Lower.BlockCompare
namespace Fto.Lower.BlockLadder
open LegalCoordinates LegalEdges GlobalCheckerBBridge NativeRotation
open GlobalCheckerOrbit (block)
open ExitMenu.Palettes (SameBase Pair ranks bijection)
open Algebra (Shift Edge eWord cWord tipSite ringSite offset)

theorem rowEq {s t : Position} (h : SameBase s t) : row t.val = row s.val := by
  funext i
  exact h (site i) (by unfold site; simp; omega)

theorem fixedRot {s t : Position} (eq : row t.val = row s.val)
    (w : List Shift) (r : Fin 12)
    (h : t.val = GlobalCheckerOrbit.rotate r (run s.val (w.map bMove))) : r = 0 := by
  have test : ∀ a : Fin 12, a = 0 ∨ ∃ i j, rot a (site i) = site j ∧ part i ≠ part j :=
    by decide +kernel
  rcases test r with z|⟨i,j,pij,ne⟩
  · exact z
  have g : row s.val i = row s.val (dest w j) := by
    rw [← read]
    exact (congrFun eq i).symm.trans ((congrFun h (site i)).trans
      (congrArg (run s.val (w.map bMove)) pij))
  exact False.elim (ne ((congrArg part (legal_injective s.property g)).trans (dest_spec w j).2))

theorem rigid {s t : Position} (base : SameBase s t) (b : block s.val t.val) : s = t := by
  obtain ⟨w,r,h⟩ := b
  have z := fixedRot (rowEq base) w r h
  subst r
  have v : run s.val (w.map bMove) = t.val := by
    funext j
    exact ((congrArg (run s.val (w.map bMove)) (GlobalCheckerOrbit.rotZero j).symm).trans
      (congrFun h.symm j))
  obtain ⟨hr,ht⟩ := (compatible_iff s t).mpr ⟨w,v⟩
  apply Subtype.ext
  funext i
  have gen : ∀ j, s.val (p j) = t.val (p j) := by
    intro j
    rcases Algebra.partition j with ⟨a,u,rfl⟩|⟨a,f,u,rfl⟩
    · by_cases ha : a = 2
      · subst a
        obtain ⟨v',e,g⟩ := ht u
        have sm : ∀ j, (CornerLadder.fst j).val < 36 ∧ (CornerLadder.snd j).val < 36 :=
          by decide +kernel
        have tag : CornerLadder.tag t.val (probe u) = CornerLadder.tag s.val (probe u) :=
          Prod.ext (base _ (sm _).1) (base _ (sm _).2)
        have inj : ∀ i j, probe i = probe j → i = j := by decide +kernel
        have same := inj _ _ (CornerLadder.distinguish s (tag.symm.trans e))
        rw [g,same]
      · have sm : ∀ a : Fin 3, a ≠ 2 → ∀ i, (p (tipSite a i)).val < 36 := by decide +kernel
        exact (base _ (sm a ha u)).symm
    · obtain ⟨d,g⟩ := hr f
      have sites : ∀ f j, site (atEdge (p (ringSite 0 f j))) = p (ringSite 0 f j) :=
        by decide +kernel
      have inj : ∀ f i j, atEdge (p (ringSite 0 f i)) = atEdge (p (ringSite 0 f j)) → i = j :=
        by decide +kernel
      have e : u = u+d := by
        apply inj f
        apply legal_injective s.property
        unfold row
        rw [sites,sites,← g 0 u]
        exact (base _ (by rw [← sites f u]; unfold site; simp; omega)).symm
      exact (congrArg (fun k => s.val (p (ringSite a f k))) e).trans (g a u).symm
  simpa only [invol] using gen (p i)

#print axioms rigid
end Fto.Lower.BlockLadder

namespace Fto.Lower.BlockLadder
open LegalCoordinates LegalEdges GlobalCheckerBBridge
open GlobalCheckerOrbit (block blockRefl blockTrans blockSymm)
open ExitMenu.Palettes (SameBase Pair ranks bijection)
open Algebra (Shift Edge eWord cWord tipSite ringSite offset)
open RotationPopulation (normalize)
open LegalSymmetrySchedule (rank)

theorem sameEdgeChoice (s t : Position) (h : row t.val = row s.val) :
    ∃ u : Position, SameBase s u ∧ block t.val u.val := by
  obtain ⟨w,e,c⟩ := prescribe t 0 (cornerRank s.val s.property)
  let u : Position := ⟨_,legal_run t.property (w.map bMove)⟩
  refine ⟨u,?_,⟨w,0,funext (fun i => congrArg u.val (GlobalCheckerOrbit.rotZero i).symm)⟩⟩
  intro i hi
  by_cases hc : i.val < 24
  · exact (c i hc).trans (cornerRank_spec _ s.property i hc).symm
  have cover : ∀ j : Site, 24 ≤ j.val → j.val < 36 → ∃ f a, j = p (ringSite 0 f a) :=
    by decide +kernel
  have equal : t.val i = s.val i := by
    have g : site (atEdge i) = i := by
      apply Fin.ext
      simp only [atEdge,site,Fin.val_ofNat]
      omega
    simpa only [row,g] using congrFun h (atEdge i)
  refine Eq.trans ?_ equal
  obtain ⟨f,a,rfl⟩ := cover i (by omega) hi
  have g := ringRead t.val w f 0 a
  rw [e,Algebra.offset_zero] at g
  simpa using g

abbrev PaletteIndex := Fin 136604160000
def unpack (n : PaletteIndex) : Pair :=
  (⟨n.val / 369600,by omega⟩,⟨n.val % 369600,by omega⟩)
def pack (a : Pair) : PaletteIndex := ⟨a.1.val*369600+a.2.val,by omega⟩
theorem unpackPack (a : Pair) : unpack (pack a) = a := by
  apply Prod.ext <;> apply Fin.ext <;> simp only [unpack,pack] <;> omega
theorem packUnpack (i : PaletteIndex) : pack (unpack i) = i := by
  apply Fin.ext; simp only [unpack,pack]; omega

noncomputable def select (s : Position) (i : PaletteIndex) :=
  Classical.choose ((bijection s).2 (unpack i))

theorem selectRank (s : Position) (i : PaletteIndex) : ranks (select s i).val = unpack i :=
  Classical.choose_spec ((bijection s).2 (unpack i))

noncomputable def bank (s : Position) :=
  (List.finRange 136604160000).map (fun i => (select s i).val)

theorem inBank (s t : Position) : t ∈ bank s ↔ SameBase s t := by
  constructor
  · intro h
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp h
    exact (select s i).property
  · intro h
    have eq : select s (pack (ranks t)) = ⟨t,h⟩ := by
      apply (bijection s).1
      exact (selectRank _ _).trans (unpackPack _)
    exact List.mem_map.mpr ⟨_,List.mem_finRange _,congrArg Subtype.val eq⟩

theorem bankApart (s : Position) : (bank s).Pairwise apart := by
  apply List.pairwise_map.mpr
  apply (List.nodup_finRange _).imp
  intro i j ne b
  have same : SameBase (select s i).val (select s j).val :=
    fun x hx => ((select s j).property x hx).trans ((select s i).property x hx).symm
  have eq := rigid same b
  have e := (selectRank s i).symm.trans ((congrArg ranks eq).trans (selectRank s j))
  exact ne ((packUnpack i).symm.trans ((congrArg pack e).trans (packUnpack j)))

def stripe (s : Position) : RegionMass.Region := unionOf (bank s)

theorem stripeMass (s : Position) : RegionMass.HasMass (stripe s) 127468073779200000 := by
  have h := account (bankApart s)
  rw [show (bank s).length = 136604160000 by simp [bank]] at h
  exact h

#print axioms stripeMass
#print axioms sameEdgeChoice
end Fto.Lower.BlockLadder
