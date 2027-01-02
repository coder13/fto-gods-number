import Fto.Lower.DoubleRectangleData
namespace Fto.Lower.CheckerRectangle.Trim
open LegalCoordinates LegalEdges GlobalCheckerBBridge BlockLadder Algebra BlockRelabel
open Double (Input start value)

def exception (a : Edge) : List Shift :=
  if a ∈ ([44,50,52,68,70,76] : List Edge) then [] else [0,1,0,1,3,5,2,4,3]

theorem uniqueTail (w : List Shift) (h : Shell.isTail w) :
    cWord w = cWord (exception (eWord w)) := by
  obtain ⟨p,hp,hc,he⟩ := h
  have ok : ∀ p ∈ Shell.tails, ∀ j, Shell.perm p.1 j = cWord (exception p.2) j := by decide +kernel
  rw [he,hc]
  exact funext (ok p hp)

theorem onto (w : Corner → List Shift) (inj : Function.Injective (fun i => cWord (w i)))
    (v : List Shift) : ∃ i, cWord (w i) = cWord v := by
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
  exact ⟨i,align _ _ hi⟩

def entry (x : Double.Input) (t : Position) :=
  ∃ v : List Shift, eWord v = x.2 ∧ cWord v ≠ cWord (exception x.2) ∧
    run (Double.start x.1).val (v.map move) = t.val

def partialEntry (s : Position) (a : Edge) (t : Position) :=
  ∃ v : List Shift, eWord v = a ∧ cWord v ≠ cWord (exception a) ∧ run s.val (v.map move) = t.val

def Separates (s : Position) (a : Edge) :=
  ∀ w v : List Shift, eWord w = a → eWord v = a →
    GlobalCheckerOrbit.block (run s.val (w.map move)) (run s.val (v.map move)) → cWord w = cWord v

theorem forward (s : Position) (a : Edge) (marks : Function.Injective (mark s.val)) :
    Separates s a := by
  intro w v hw hv b
  let t := fun r : List Shift => (⟨_,legal_run s.property (r.map move)⟩ : Position)
  have same := held (s:=t w) (t:=t v) (rowSame s.val (hv.trans hw.symm)) b
  funext k
  apply marks
  rw [← markRun,← markRun]
  exact same k

theorem partialBy (s : Position) (a : Edge) (sep : Separates s a)
    {n : Nat} (hs : within s.val n) :
    ∃ l : List Position, l.length = 11519 ∧ l.Pairwise apart ∧
    (∀ t, t ∈ l ↔ partialEntry s a t) ∧
    ∀ t ∈ l, signature t.val = edgeKey s.val a ∧ within t.val (n+10) := by
  obtain ⟨w,hw,inj⟩ := choices a
  obtain ⟨bad,hbad⟩ := onto w inj (exception a)
  let ids := (List.finRange 11520).erase bad
  have mem (i : Corner) : i ∈ ids ↔ i ≠ bad := by
    simp only [ids,(List.nodup_finRange _).mem_erase_iff,List.mem_finRange,and_true]
  let t := fun i => (⟨_,legal_run s.property ((w i).map move)⟩ : Position)
  refine ⟨ids.map t,?_,?_,?_,?_⟩
  · rw [List.length_map,List.length_erase_of_mem (List.mem_finRange bad),List.length_finRange]
  · apply List.pairwise_map.mpr
    apply ((List.nodup_finRange _).erase bad).imp
    intro i j ne b
    exact ne (inj (sep (w i) (w j) (hw i) (hw j) b))
  · intro u
    constructor
    · intro h
      obtain ⟨i,hi,rfl⟩ := List.mem_map.mp h
      exact ⟨w i,hw i,fun e => (mem i).mp hi (inj (e.trans hbad.symm)),rfl⟩
    · rintro ⟨v,hv,ne,eq⟩
      obtain ⟨i,hi⟩ := onto w inj v
      exact List.mem_map.mpr ⟨i,(mem i).mpr (fun e => ne (hi.symm.trans (e.symm ▸ hbad))),
        Subtype.ext ((Algebra.sameRun hi ((hw i).trans hv.symm) s.val).trans eq)⟩
  · intro u hu
    obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hu
    have pathEq : ∀ e, eWord (path e) = e := by decide +kernel
    refine ⟨signatureRow (rowSame s.val ((hw i).trans (pathEq a).symm)),?_⟩
    rcases Shell.sparse HA.valid (w i) with h|v
    · have e := uniqueTail _ h
      rw [hw] at e
      exact False.elim ((mem i).mp hi (inj (e.trans hbad.symm)))
    · exact Shell.via _ hs _ v

theorem partialRow (s : Position) (a : Edge) (marks : Function.Injective (mark s.val))
    {n : Nat} (hs : within s.val n) :
    ∃ l : List Position, l.length = 11519 ∧ l.Pairwise apart ∧
    (∀ t, t ∈ l ↔ partialEntry s a t) ∧
    ∀ t ∈ l, signature t.val = edgeKey s.val a ∧ within t.val (n+10) := by
  exact partialBy s a (forward s a marks) hs

theorem rowProof (x : Double.Input) : ∃ l : List Position, l.length = 11519 ∧ l.Pairwise apart ∧
    (∀ t, t ∈ l ↔ entry x t) ∧
    ∀ t ∈ l, signature t.val = Double.value x ∧ RegionMass.Sound (region t) 23 := by
  let s := Double.start x.1
  let a := x.2
  have hs : within s.val 2 := by
      refine ⟨Fto.Lower.undo (Double.opening x.1),?_,?_⟩
      · rw [undo_length]
        exact (by decide +kernel : ∀ a b, (Double.opening (a,b)).length ≤ 2) x.1.1 x.1.2
      · change goal (run (run solved _) _)
        rw [run_undo]
        exact ⟨0,funext (by decide +kernel)⟩
  obtain ⟨l,d,q,f,g⟩ := partialRow s a (fun _ _ => Double.inj _ _ _) hs
  exact ⟨l,d,q,f,fun t h => ⟨(g t h).1,short (g t h).2⟩⟩

#print axioms rowProof
end Fto.Lower.CheckerRectangle.Trim
