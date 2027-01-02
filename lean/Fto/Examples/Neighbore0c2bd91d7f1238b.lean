import Fto.Examples.Neighbore0c2bd91d7f1238bPart0
import Fto.Examples.Neighbore0c2bd91d7f1238bPart1
import Fto.Examples.Neighbore0c2bd91d7f1238bPart2
import Fto.Examples.Neighbore0c2bd91d7f1238bPart3
import Fto.Examples.Neighbore0c2bd91d7f1238bPart4
namespace Fto.Examples.Neighbore0c2bd91d7f1238b
open Fto.FamilyCertificate

theorem all_corners (i : Fin 11520) :
    within (Fto.Fibre.join base (Fto.Fibre.corner i)) 23 := by
  by_cases h0 : i.val / 256 = 0
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 0 b0 rfl rfl g0 l0 i h0
  by_cases h1 : i.val / 256 = 1
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 1 b1 rfl rfl g1 l1 i h1
  by_cases h2 : i.val / 256 = 2
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 2 b2 rfl rfl g2 l2 i h2
  by_cases h3 : i.val / 256 = 3
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 3 b3 rfl rfl g3 l3 i h3
  by_cases h4 : i.val / 256 = 4
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 4 b4 rfl rfl g4 l4 i h4
  by_cases h5 : i.val / 256 = 5
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 5 b5 rfl rfl g5 l5 i h5
  by_cases h6 : i.val / 256 = 6
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 6 b6 rfl rfl g6 l6 i h6
  by_cases h7 : i.val / 256 = 7
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 7 b7 rfl rfl g7 l7 i h7
  by_cases h8 : i.val / 256 = 8
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 8 b8 rfl rfl g8 l8 i h8
  by_cases h9 : i.val / 256 = 9
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 9 b9 rfl rfl g9 l9 i h9
  by_cases h10 : i.val / 256 = 10
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 10 b10 rfl rfl g10 l10 i h10
  by_cases h11 : i.val / 256 = 11
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 11 b11 rfl rfl g11 l11 i h11
  by_cases h12 : i.val / 256 = 12
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 12 b12 rfl rfl g12 l12 i h12
  by_cases h13 : i.val / 256 = 13
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 13 b13 rfl rfl g13 l13 i h13
  by_cases h14 : i.val / 256 = 14
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 14 b14 rfl rfl g14 l14 i h14
  by_cases h15 : i.val / 256 = 15
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 15 b15 rfl rfl g15 l15 i h15
  by_cases h16 : i.val / 256 = 16
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 16 b16 rfl rfl g16 l16 i h16
  by_cases h17 : i.val / 256 = 17
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 17 b17 rfl rfl g17 l17 i h17
  by_cases h18 : i.val / 256 = 18
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 18 b18 rfl rfl g18 l18 i h18
  by_cases h19 : i.val / 256 = 19
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 19 b19 rfl rfl g19 l19 i h19
  by_cases h20 : i.val / 256 = 20
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 20 b20 rfl rfl g20 l20 i h20
  by_cases h21 : i.val / 256 = 21
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 21 b21 rfl rfl g21 l21 i h21
  by_cases h22 : i.val / 256 = 22
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 22 b22 rfl rfl g22 l22 i h22
  by_cases h23 : i.val / 256 = 23
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 23 b23 rfl rfl g23 l23 i h23
  by_cases h24 : i.val / 256 = 24
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 24 b24 rfl rfl g24 l24 i h24
  by_cases h25 : i.val / 256 = 25
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 25 b25 rfl rfl g25 l25 i h25
  by_cases h26 : i.val / 256 = 26
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 26 b26 rfl rfl g26 l26 i h26
  by_cases h27 : i.val / 256 = 27
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 27 b27 rfl rfl g27 l27 i h27
  by_cases h28 : i.val / 256 = 28
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 28 b28 rfl rfl g28 l28 i h28
  by_cases h29 : i.val / 256 = 29
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 29 b29 rfl rfl g29 l29 i h29
  by_cases h30 : i.val / 256 = 30
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 30 b30 rfl rfl g30 l30 i h30
  by_cases h31 : i.val / 256 = 31
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 31 b31 rfl rfl g31 l31 i h31
  by_cases h32 : i.val / 256 = 32
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 32 b32 rfl rfl g32 l32 i h32
  by_cases h33 : i.val / 256 = 33
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 33 b33 rfl rfl g33 l33 i h33
  by_cases h34 : i.val / 256 = 34
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 34 b34 rfl rfl g34 l34 i h34
  by_cases h35 : i.val / 256 = 35
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 35 b35 rfl rfl g35 l35 i h35
  by_cases h36 : i.val / 256 = 36
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 36 b36 rfl rfl g36 l36 i h36
  by_cases h37 : i.val / 256 = 37
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 37 b37 rfl rfl g37 l37 i h37
  by_cases h38 : i.val / 256 = 38
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 38 b38 rfl rfl g38 l38 i h38
  by_cases h39 : i.val / 256 = 39
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 39 b39 rfl rfl g39 l39 i h39
  by_cases h40 : i.val / 256 = 40
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 40 b40 rfl rfl g40 l40 i h40
  by_cases h41 : i.val / 256 = 41
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 41 b41 rfl rfl g41 l41 i h41
  by_cases h42 : i.val / 256 = 42
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 42 b42 rfl rfl g42 l42 i h42
  by_cases h43 : i.val / 256 = 43
  · exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 43 b43 rfl rfl g43 l43 i h43
  have hi : i.val / 256 = 44 := by have := i.isLt; omega
  exact chunk_index base (fun p => Nat.lt_trans (bound p) (by decide : 60 < 256)) 44 b44 rfl rfl g44 l44 i hi

theorem covered {s : State} (hs : legal s) (hb : Fto.Fibre.sameBase s base) :
    within s 23 := family base bound all_corners hs hb

#print axioms covered
end Fto.Examples.Neighbore0c2bd91d7f1238b
