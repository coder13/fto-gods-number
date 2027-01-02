import Std

namespace Fto.Lower.ArrivalCosets

/-- A disjoint union of source slices, one per selected tail. The
edge key recovers the tail. Its inverse then recovers the source. -/
theorem separate {X I E : Type} (emit undo : I → X → X) (key : X → E)
    (tag : I → E) (allowed : I → X → Prop)
    (recover : ∀ i x, undo i (emit i x) = x)
    (identify : ∀ i x, allowed i x → key (emit i x) = tag i)
    (unique : ∀ i j, tag i = tag j → i = j)
    (i j : I) (x y : X) (hx : allowed i x) (hy : allowed j y)
    (same : emit i x = emit j y) : i = j ∧ x = y := by
  have eq := unique i j (by rw [← identify i x hx, ← identify j y hy, same])
  subst j
  exact ⟨rfl, by rw [← recover i x, same, recover]⟩

/-- Left translations act on edge labels, right moves on positions.
Normalizing the label representative does not change the next key. -/
theorem right_step {E G K : Type} (left : G → E → E)
    (move : E → E) (key : E → K)
    (commute : ∀ g x, move (left g x) = left g (move x))
    (constant : ∀ g x, key (left g x) = key x)
    (x : E) (g : G) : key (move (left g x)) = key (move x) := by
  rw [commute, constant]

theorem selected :
    394709760 + 8*394568478 + 72*364288869 + 608*169763859 +
    4452*41652387 + 29326*8078877 = 555354056250 := by decide +kernel

#print axioms separate
#print axioms right_step
#print axioms selected
end Fto.Lower.ArrivalCosets

namespace Fto.Lower.ArrivalCosets
/-- An alternate prefix can be used with every common ending. The
primary preimage need only be in a projected superset of the bank. -/
theorem paired {X P : Type} (a b undoB tail undoTail : X → X)
    (proj : X → P) (bank : P → Prop)
    (hb : ∀ x, undoB (b x) = x) (ht : ∀ x, undoTail (tail x) = x)
    (x y : X) (hx : ¬ bank (proj (undoB (a x)))) (hy : bank (proj y)) :
    tail (a x) ≠ tail (b y) := by
  intro h
  have eq := congrArg undoTail h
  rw [ht, ht] at eq
  apply hx
  rw [eq, hb]
  exact hy

theorem paired_total : 555354056250 + 7358118432 + 28172372601 +
    57131615331 + 79826123103 = 727842285717 := by decide +kernel
#print axioms paired
#print axioms paired_total
end Fto.Lower.ArrivalCosets

namespace Fto.Lower.ArrivalCosets
/-- The best seed at a quotient vertex need not use its first path.
Any representative of the predecessor coset gives the same successor. -/
theorem extend_pair {X K M : Type} (key : X → K) (extend : X → M → X)
    (compatible : ∀ x y m, key x = key y → key (extend x m) = key (extend y m))
    (x a b : X) (m : M) (ha : key a = key x) (hb : key b = key x) :
    key (extend a m) = key (extend x m) ∧ key (extend b m) = key (extend x m) :=
  ⟨compatible a x m ha, compatible b x m hb⟩

theorem ten_turn_total :
    555354056250 + 166324*1425087 + 692253*237303 + 1408578*39339 +
      636210*6345 + 18948*846 = 1016118772497 ∧
    1016118772497 + 7358118432 + 32085369351 + 70284021192 +
      104411177160 + 119581708311 + 97326834759 + 40966163712 +
      3440271660 + 13918254 = 1491586355328 ∧
    2956780 - (24+224+2000+15308+99274+484087+1222176+629120+18945)
      = 485622 := by decide +kernel
#print axioms ten_turn_total
#print axioms extend_pair
end Fto.Lower.ArrivalCosets
