import Fto.Lower.BalancedCount

/-! A bijection between balanced centre strings and their bounded indices. -/
namespace Fto.Lower.BalancedIndex
open Fto.Lower.BalancedEnumeration Fto.Lower.BalancedCount

def Balanced (w : List Colour) : Prop := w.length = 12 ∧ Fits (tup 3 3 3 3) w

def catalogue : List (List Colour) := words 12 (tup 3 3 3 3)

theorem catalogue_length : catalogue.length = 369600 := balanced_length
theorem catalogue_nodup : catalogue.Nodup := words_nodup _ _

theorem mem_catalogue (w : List Colour) : w ∈ catalogue ↔ Balanced w :=
  mem_words _ _ _

def decode (i : Fin 369600) : List Colour :=
  catalogue[i.val]'(by rw [catalogue_length]; exact i.isLt)

theorem decode_balanced (i : Fin 369600) : Balanced (decode i) :=
  (mem_catalogue _).mp (List.getElem_mem _)

def encode (w : List Colour) (h : Balanced w) : Fin 369600 :=
  ⟨catalogue.idxOf w, by
    rw [← catalogue_length]
    exact List.idxOf_lt_length_of_mem ((mem_catalogue _).mpr h)⟩

theorem decode_encode (w : List Colour) (h : Balanced w) : decode (encode w h) = w := by
  exact List.getElem_idxOf (List.idxOf_lt_length_of_mem ((mem_catalogue _).mpr h))

theorem encode_decode (i : Fin 369600) : encode (decode i) (decode_balanced i) = i := by
  apply Fin.ext
  exact catalogue_nodup.idxOf_getElem i.val _

theorem decode_injective : Function.Injective decode := by
  intro i j h
  have e := congrArg (fun w => catalogue.idxOf w) h
  change catalogue.idxOf (catalogue[i.val]'_) = catalogue.idxOf (catalogue[j.val]'_) at e
  rw [catalogue_nodup.idxOf_getElem, catalogue_nodup.idxOf_getElem] at e
  exact Fin.ext e

theorem decode_increasing {i j : Fin 369600} (h : i < j) :
    List.Lex (· < ·) (decode i) (decode j) := by
  have hs : catalogue.Pairwise (List.Lex (· < ·)) := words_sorted _ _
  exact List.pairwise_iff_getElem.mp hs i.val j.val
    (by rw [catalogue_length]; exact i.isLt)
    (by rw [catalogue_length]; exact j.isLt) h

end Fto.Lower.BalancedIndex
#print axioms Fto.Lower.BalancedIndex.decode_encode
#print axioms Fto.Lower.BalancedIndex.encode_decode
