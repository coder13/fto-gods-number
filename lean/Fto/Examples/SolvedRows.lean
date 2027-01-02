import Fto.Examples.SolvedRows0
import Fto.Examples.SolvedRows1
import Fto.Examples.SolvedRows2
import Fto.Examples.SolvedRows3
import Fto.Examples.SolvedRows4
namespace Fto.Examples.SolvedRows
open Sliced FamilyCertificate Fibre
set_option maxHeartbeats 3000000

private theorem bound : ∀ p, solved p < 256 := by decide +kernel

theorem checked (i : Fin 11520) (hne : i.val ≠ 7664) :
    within (join solved (corner i)) 23 := by
  by_cases h0 : i.val / 256 = 0
  · exact chunk_index solved bound 0 b0 rfl rfl g0 l0 i h0
  by_cases h256 : i.val / 256 = 1
  · exact chunk_index solved bound 1 b256 rfl rfl g256 l256 i h256
  by_cases h512 : i.val / 256 = 2
  · exact chunk_index solved bound 2 b512 rfl rfl g512 l512 i h512
  by_cases h768 : i.val / 256 = 3
  · exact chunk_index solved bound 3 b768 rfl rfl g768 l768 i h768
  by_cases h1024 : i.val / 256 = 4
  · exact chunk_index solved bound 4 b1024 rfl rfl g1024 l1024 i h1024
  by_cases h1280 : i.val / 256 = 5
  · exact chunk_index solved bound 5 b1280 rfl rfl g1280 l1280 i h1280
  by_cases h1536 : i.val / 256 = 6
  · exact chunk_index solved bound 6 b1536 rfl rfl g1536 l1536 i h1536
  by_cases h1792 : i.val / 256 = 7
  · exact chunk_index solved bound 7 b1792 rfl rfl g1792 l1792 i h1792
  by_cases h2048 : i.val / 256 = 8
  · exact chunk_index solved bound 8 b2048 rfl rfl g2048 l2048 i h2048
  by_cases h2304 : i.val / 256 = 9
  · exact chunk_index solved bound 9 b2304 rfl rfl g2304 l2304 i h2304
  by_cases h2560 : i.val / 256 = 10
  · exact chunk_index solved bound 10 b2560 rfl rfl g2560 l2560 i h2560
  by_cases h2816 : i.val / 256 = 11
  · exact chunk_index solved bound 11 b2816 rfl rfl g2816 l2816 i h2816
  by_cases h3072 : i.val / 256 = 12
  · exact chunk_index solved bound 12 b3072 rfl rfl g3072 l3072 i h3072
  by_cases h3328 : i.val / 256 = 13
  · exact chunk_index solved bound 13 b3328 rfl rfl g3328 l3328 i h3328
  by_cases h3584 : i.val / 256 = 14
  · exact chunk_index solved bound 14 b3584 rfl rfl g3584 l3584 i h3584
  by_cases h3840 : i.val / 256 = 15
  · exact chunk_index solved bound 15 b3840 rfl rfl g3840 l3840 i h3840
  by_cases h4096 : i.val / 256 = 16
  · exact chunk_index solved bound 16 b4096 rfl rfl g4096 l4096 i h4096
  by_cases h4352 : i.val / 256 = 17
  · exact chunk_index solved bound 17 b4352 rfl rfl g4352 l4352 i h4352
  by_cases h4608 : i.val / 256 = 18
  · exact chunk_index solved bound 18 b4608 rfl rfl g4608 l4608 i h4608
  by_cases h4864 : i.val / 256 = 19
  · exact chunk_index solved bound 19 b4864 rfl rfl g4864 l4864 i h4864
  by_cases h5120 : i.val / 256 = 20
  · exact chunk_index solved bound 20 b5120 rfl rfl g5120 l5120 i h5120
  by_cases h5376 : i.val / 256 = 21
  · exact chunk_index solved bound 21 b5376 rfl rfl g5376 l5376 i h5376
  by_cases h5632 : i.val / 256 = 22
  · exact chunk_index solved bound 22 b5632 rfl rfl g5632 l5632 i h5632
  by_cases h5888 : i.val / 256 = 23
  · exact chunk_index solved bound 23 b5888 rfl rfl g5888 l5888 i h5888
  by_cases h6144 : i.val / 256 = 24
  · exact chunk_index solved bound 24 b6144 rfl rfl g6144 l6144 i h6144
  by_cases h6400 : i.val / 256 = 25
  · exact chunk_index solved bound 25 b6400 rfl rfl g6400 l6400 i h6400
  by_cases h6656 : i.val / 256 = 26
  · exact chunk_index solved bound 26 b6656 rfl rfl g6656 l6656 i h6656
  by_cases h6912 : i.val / 256 = 27
  · exact chunk_index solved bound 27 b6912 rfl rfl g6912 l6912 i h6912
  by_cases h7168 : i.val / 256 = 28
  · exact chunk_index solved bound 28 b7168 rfl rfl g7168 l7168 i h7168
  by_cases h7680 : i.val / 256 = 30
  · exact chunk_index solved bound 30 b7680 rfl rfl g7680 l7680 i h7680
  by_cases h7936 : i.val / 256 = 31
  · exact chunk_index solved bound 31 b7936 rfl rfl g7936 l7936 i h7936
  by_cases h8192 : i.val / 256 = 32
  · exact chunk_index solved bound 32 b8192 rfl rfl g8192 l8192 i h8192
  by_cases h8448 : i.val / 256 = 33
  · exact chunk_index solved bound 33 b8448 rfl rfl g8448 l8448 i h8448
  by_cases h8704 : i.val / 256 = 34
  · exact chunk_index solved bound 34 b8704 rfl rfl g8704 l8704 i h8704
  by_cases h8960 : i.val / 256 = 35
  · exact chunk_index solved bound 35 b8960 rfl rfl g8960 l8960 i h8960
  by_cases h9216 : i.val / 256 = 36
  · exact chunk_index solved bound 36 b9216 rfl rfl g9216 l9216 i h9216
  by_cases h9472 : i.val / 256 = 37
  · exact chunk_index solved bound 37 b9472 rfl rfl g9472 l9472 i h9472
  by_cases h9728 : i.val / 256 = 38
  · exact chunk_index solved bound 38 b9728 rfl rfl g9728 l9728 i h9728
  by_cases h9984 : i.val / 256 = 39
  · exact chunk_index solved bound 39 b9984 rfl rfl g9984 l9984 i h9984
  by_cases h10240 : i.val / 256 = 40
  · exact chunk_index solved bound 40 b10240 rfl rfl g10240 l10240 i h10240
  by_cases h10496 : i.val / 256 = 41
  · exact chunk_index solved bound 41 b10496 rfl rfl g10496 l10496 i h10496
  by_cases h10752 : i.val / 256 = 42
  · exact chunk_index solved bound 42 b10752 rfl rfl g10752 l10752 i h10752
  by_cases h11008 : i.val / 256 = 43
  · exact chunk_index solved bound 43 b11008 rfl rfl g11008 l11008 i h11008
  by_cases h11264 : i.val / 256 = 44
  · exact chunk_index solved bound 44 b11264 rfl rfl g11264 l11264 i h11264
  have range : 7424 ≤ i.val ∧ i.val < 7680 := by omega
  by_cases low : i.val < 7664
  · let j : Fin 256 := ⟨i.val - 7408, by omega⟩
    have he : 7408+j.val = i.val := by dsimp [j]; omega
    have hw := chunk solved bound 7408 b7408 rfl rfl g7408 l7408 j (by omega)
    rwa [show (⟨7408+j.val,by omega⟩ : Fin 11520) = i from Fin.ext he] at hw
  · let j : Fin 256 := ⟨i.val - 7665, by omega⟩
    have he : 7665+j.val = i.val := by dsimp [j]; omega
    have hw := chunk solved bound 7665 b7665 rfl rfl g7665 l7665 j (by omega)
    rwa [show (⟨7665+j.val,by omega⟩ : Fin 11520) = i from Fin.ext he] at hw

def twist : State := readSite 0x2b2b2b2a2a2a292929282828272727262626252525242424232221201f1e1d1c1b1a1918030004010605070200030506010402070301070504000602

theorem remaining : join solved (corner 7664) = twist :=
  funext (by decide +kernel : ∀ p, join solved (corner 7664) p = twist p)

theorem complete_if (h : within twist 23) {s : State} (hs : legal s)
    (hb : sameBase s solved) : within s 23 := by
  apply family solved (by decide +kernel) _ hs hb
  intro i
  by_cases e : i.val = 7664
  · rw [show i = 7664 from Fin.ext e,remaining]
    exact h
  exact checked i e

#print axioms checked
#print axioms remaining
#print axioms complete_if
end Fto.Examples.SolvedRows
