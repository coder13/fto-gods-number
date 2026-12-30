import Fto.FastPair
import Fto.Twin

namespace Fto.Physical.KeyBatch
open Sliced Algebra Coverage

def matchTips (x y : State) (a b : Tip → Tip) (i f : Bool) : Prop :=
  ∀ r : Fin 2, ∀ j : Tip,
    (if i then y else x) (tipSite (Fin.ofNat 3 r.val) (a (if f then Algebra.flip j else j))) =
    (if i then x else y) (tipSite (Fin.ofNat 3 r.val) (a (b j)))

private theorem undoWord (v : Block) (j : Tip) : cWord (back v) (cWord v j) = j := by
  induction v with
  | nil => rfl
  | cons m v ih =>
    rw [back,c_append,cWord]
    change cWord (back v) (turn (undo m) (turn m (cWord v j))) = j
    unfold Algebra.turn
    rw [undo_inverse,corner_inv']
    exact ih

private theorem distinguish : ∀ j l : Tip,
    (∀ r : Fin 2, solved (tipSite (Fin.ofNat 3 r.val) j) =
      solved (tipSite (Fin.ofNat 3 r.val) l)) → j = l := by decide +kernel

private theorem smallTip : ∀ (r : Fin 2) (j : Tip),
    (tipSite (Fin.ofNat 3 r.val) j).val < 24 := by decide +kernel

theorem finishMatch (p q : Page) (key : p.start = q.start) (size : p.count = q.count)
    (hp : p.goodAt 12 = true) (hq : q.goodAt 13 = true) (k : Fin p.count)
    (a b : Tip → Tip) (i f : Bool) (z : Shell.Index) (good : Relative13.fast z = true)
    (onto : ∀ j : Tip, ∃ l, a l = j) (ontoB : ∀ j : Tip, ∃ l, b l = j)
    (rel : ∀ j : Tip, (if i then Shell.perm z (a (b j)) = a (if f then Algebra.flip j else j)
      else Shell.perm z (a (if f then Algebra.flip j else j)) = a (b j)))
    (matched : matchTips (lane p.batch.start k.val) (lane q.batch.start k.val) a b i f)
    (w : Block) : within (run (keyState p.ring (p.key k)) (turns w)) 22 := by
  let l : Fin q.count := ⟨k.val,size ▸ k.isLt⟩
  obtain ⟨u,hu⟩ := replayA k.isLt p.start p.pairs
  obtain ⟨v,hv⟩ := replayA l.isLt q.start q.pairs
  rw [p.beginAt] at hu
  have same : lane q.start l.val = keyState p.ring (p.key k) := by rw [← key]; exact p.beginAt k
  rw [same] at hv
  change run (keyState p.ring (p.key k)) (turns v) = lane q.batch.start k.val at hv
  change run _ _ = lane p.batch.start k.val at hu
  simp only [Page.goodAt,Bool.and_eq_true,decide_eq_true_eq] at hp hq
  refine Relative13.twoAnchors _ u v (Relative13.sufficient good ?_) ?_ ?_ w
  · rw [← hu,← hv] at matched
    have eq (j : Tip) : cWord u j = cWord v (Shell.perm z j) := by
      apply distinguish
      intro r
      cases i
      · obtain ⟨t,rfl⟩ := onto j
        let m := if f then Algebra.flip t else t
        have e : (if f then Algebra.flip m else m) = t := by cases f <;> simp [m,Algebra.flip_flip]
        have h := matched r m
        have g := rel m
        simp only [Bool.false_eq_true, ite_false,e] at g h
        rw [g]
        simpa only [turns,tips,keyState,smallTip,ite_true] using h
      · obtain ⟨t,rfl⟩ := onto j
        obtain ⟨m,rfl⟩ := ontoB t
        have h := matched r m
        have g := rel m
        simp only [ite_true] at g h
        rw [g]
        simpa only [turns,tips,keyState,smallTip,ite_true] using h.symm
    funext j
    rw [c_append,Function.comp_apply,eq,undoWord]
  · change within (run _ (turns u)) 12
    rw [hu]
    exact weaken (replayBound p.batch hp.2 k) hp.1
  · change within (run _ (turns v)) 13
    rw [hv]
    exact weaken (replayBound q.batch hq.2 l) hq.1

end Fto.Physical.KeyBatch
