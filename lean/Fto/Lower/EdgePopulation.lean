import Fto.Lower.EdgeLadderData
import Fto.EdgeCodec
namespace Fto.Lower.EdgeLadder
open LegalEdges LegalCoordinates Fto.Physical.ProductGraph EdgeNumber
set_option maxHeartbeats 450000

def paint (v : Nat) := EdgeSites.flat (Unshuffle.swap 12 0 (Fin.ofNat 12 (v-24)))
theorem paintInj (s : Position) (i : Fin 12) (t : Position)
    (h : paint (row s.val i) = paint (row t.val i)) : row s.val i = row t.val i := by
  have check : ∀ a b : Fin 12, paint (24+a.val) = paint (24+b.val) → a.val = b.val :=
    by decide +kernel
  have a := legal_range s.property i
  have b := legal_range t.property i
  have eq := check ⟨row s.val i - 24, by omega⟩ ⟨row t.val i - 24, by omega⟩
  simp only [Nat.add_sub_of_le a.1,Nat.add_sub_of_le b.1] at eq
  have := eq h
  omega

theorem coded (s : Position) : ∃ c : Code,
    EdgeClosure.all.draw c = paint ∘ row s.val ∧ total c = true := by
  have hs : EdgeLayout.Signed EdgeSites.flat (paint ∘ row solved) true := by
    have h : paint ∘ row solved = EdgeSites.flat ∘ Unshuffle.swap 12 0 :=
      funext (by decide +kernel : ∀ i, paint (row solved i) = EdgeSites.flat (Unshuffle.swap 12 0 i))
    rw [h]
    exact .next .start 0
  apply EdgeClosure.all.close
  rw [EdgeClosure.reference]
  exact hs.chain ((legal_even s.property).map paint)

def pack (c : Code) : Fin 239500800 :=
  let a := c.2.1.2
  let b := c.2.2.2.1.2
  let d := c.2.2.2.2.2.1.2
  let e := c.2.2.2.2.2.2.2
  ⟨(((encode c).val * 3 + a.val) * 3 + b.val) * 9 + d.val * 3 + e.val,by
    have h : (encode c).val < 2956800 := (encode c).isLt
    omega⟩

theorem pack_inj {c d : Code} (hc : total c = true) (hd : total d = true)
    (h : pack c = pack d) : c = d := by
  have v := congrArg Fin.val h
  simp only [pack] at v
  have e : encode c = encode d := by apply Fin.ext; omega
  have cleanEq := (roundtrip c hc).symm.trans ((congrArg decode e).trans (roundtrip d hd))
  rw [e] at v
  rcases c with ⟨a,⟨x,i⟩,b,⟨y,j⟩,f,⟨z,k⟩,⟨w,l⟩⟩
  rcases d with ⟨a',⟨x',i'⟩,b',⟨y',j'⟩,f',⟨z',k'⟩,⟨w',l'⟩⟩
  dsimp only at v
  simp only [clean,Prod.mk.injEq] at cleanEq
  simp only [Prod.mk.injEq]
  exact ⟨cleanEq.1,⟨cleanEq.2.1.1,by omega⟩,cleanEq.2.2.1,
    ⟨cleanEq.2.2.2.1.1,by omega⟩,cleanEq.2.2.2.2.1,
    ⟨cleanEq.2.2.2.2.2.1.1,by omega⟩,cleanEq.2.2.2.2.2.2.1,by omega⟩

noncomputable def number (s : Position) := pack (Classical.choose (coded s))

theorem equalRow {s t : Position} (h : number s = number t) : row s.val = row t.val := by
  obtain ⟨a,b⟩ := Classical.choose_spec (coded s)
  obtain ⟨c,d⟩ := Classical.choose_spec (coded t)
  funext i
  apply paintInj s i t
  exact congrFun (a.symm.trans ((congrArg EdgeClosure.all.draw (pack_inj b d h)).trans c)) i

#print axioms equalRow
end Fto.Lower.EdgeLadder
