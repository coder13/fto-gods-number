import Fto.Lower.NearBlock

namespace Fto.Lower.NearRectangle
open LegalCoordinates BlockLadder CheckerRectangle BlockRelabel Algebra
open RegionMass (Region HasMass Sound)

structure Input where
  u : Move
  v : Move
  w : Move
  a : Edge

def origin (u v w : Move) : Position :=
  ⟨_,show legal (run solved [u,v,w]) from ⟨_,rfl⟩⟩

def base (i : Input) := origin i.u i.v i.w

def valid (i : Input) := ∀ j k, mark (base i).val j = mark (base i).val k → j = k
instance (i : Input) : Decidable (valid i) := by unfold valid; infer_instance
def label (i : Input) := edgeKey (base i).val i.a
def anchor (i : Input) := Trim.partialEntry (base i) i.a
def piece (i : Input) : Region := fun x => ∃ t, anchor i t ∧ NearBlock.patch t x
def area (l : List Input) : Region := fun x => ∃ i ∈ l, piece i x

theorem sumPatches (l : List Position) (h : l.Pairwise apart) :
    HasMass (fun x => ∃ t ∈ l, NearBlock.patch t x) (l.length*933088) := by
  induction l with
  | nil => exact ⟨[],by simp,rfl,by simp⟩
  | cons s l ih =>
    obtain ⟨sep,d⟩ := List.pairwise_cons.mp h
    have e : (fun x => ∃ t ∈ s::l, NearBlock.patch t x) =
        (fun x => NearBlock.patch s x ∨ ∃ t ∈ l, NearBlock.patch t x) := by
      funext x
      simp
    rw [e,List.length_cons,Nat.succ_mul,Nat.add_comm]
    apply RegionMass.disjoint (NearBlock.size s) (ih d)
    rintro x p ⟨t,ht,q⟩
    exact sep t ht ((overlap s t).mp ⟨x,p.1,q.1⟩)

theorem bySeparation (i : Input) (h : Trim.Separates (base i) i.a) :
    HasMass (piece i) (11519*933088) ∧ Sound (piece i) 23 ∧
    ∀ t, anchor i t → signature t.val = label i := by
  have hs : within (base i).val 3 := by
    refine ⟨Fto.Lower.undo [i.u,i.v,i.w],by rw [undo_length];exact Nat.le_refl _,?_⟩
    change goal (run (run solved _) _)
    rw [run_undo]
    exact ⟨0,funext (by decide +kernel)⟩
  obtain ⟨l,d,p,f,g⟩ := Trim.partialBy (base i) i.a h hs
  have e : piece i = (fun x => ∃ t ∈ l, NearBlock.patch t x) := by
    funext x
    simp only [piece,anchor,f]
  refine ⟨by rw [e,← d];exact sumPatches l p,?_,fun t ht => (g t ((f t).mpr ht)).1⟩
  rintro x ⟨t,ht,u⟩
  exact NearBlock.sound t (g t ((f t).mpr ht)).2 x u

theorem single (i : Input) (h : valid i) :
    HasMass (piece i) (11519*933088) ∧ Sound (piece i) 23 ∧
    ∀ t, anchor i t → signature t.val = label i := by
  exact bySeparation i (Trim.forward _ _ (fun _ _ => h _ _))

theorem compileSeparated {α : Type} (key : Input → α)
    (agree : ∀ i j t u, anchor i t → anchor j u →
      GlobalCheckerOrbit.block t.val u.val → key j = key i)
    (l : List Input) (ok : ∀ i ∈ l, Trim.Separates (base i) i.a) (d : (l.map key).Nodup) :
    HasMass (area l) (l.length*(11519*933088)) ∧ Sound (area l) 23 := by
  refine ⟨?_,?_⟩
  · induction l with
    | nil => exact ⟨[],by simp,rfl,by simp [area]⟩
    | cons i l ih =>
      obtain ⟨fresh,nd⟩ := List.nodup_cons.mp d
      have z := bySeparation i (ok i (by simp))
      have e : area (i::l) = (fun x => piece i x ∨ area l x) := by
        funext x
        simp [area]
      rw [e,List.length_cons,Nat.succ_mul,Nat.add_comm]
      apply RegionMass.disjoint z.1 (ih (fun j hj => ok j (List.mem_cons_of_mem _ hj)) nd)
      rintro x ⟨t,ht,p⟩ ⟨j,hj,u,hu,q⟩
      have b := (overlap t u).mp ⟨x,p.1,q.1⟩
      exact fresh (List.mem_map.mpr ⟨j,hj,agree i j t u ht hu b⟩)
  · rintro x ⟨i,hi,g⟩
    exact (bySeparation i (ok i hi)).2.1 x g

theorem compileBy {α : Type} (key : Input → α)
    (agree : ∀ i j t u, anchor i t → anchor j u →
      GlobalCheckerOrbit.block t.val u.val → key j = key i)
    (l : List Input) (ok : ∀ i ∈ l, valid i) (d : (l.map key).Nodup) :
    HasMass (area l) (l.length*(11519*933088)) ∧ Sound (area l) 23 := by
  exact compileSeparated key agree l (fun i hi => Trim.forward _ _ (fun _ _ => ok i hi _ _)) d

theorem owns {i : Input} {t : Position} (h : anchor i t) : signature t.val = label i := by
  obtain ⟨w,ew,_,hw⟩ := h
  have pathEq : ∀ a, eWord (path a) = a := by decide +kernel
  rw [← hw]
  exact signatureRow (rowSame _ (ew.trans (pathEq i.a).symm))

theorem compile (l : List Input) (ok : ∀ i ∈ l, valid i) (d : (l.map label).Nodup) :
    HasMass (area l) (l.length*(11519*933088)) ∧ Sound (area l) 23 := by
  apply compileBy label _ l ok d
  intro i j t u h g b
  exact (owns g).symm.trans ((preserved b).trans (owns h))

#print axioms compile
end Fto.Lower.NearRectangle
