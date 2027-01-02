import Fto.Lower.CheckerSymmetry
import Fto.Lower.WeightedListConcrete

namespace Fto.Lower.WeightedListClosure
open Fto Fto.Orbit Fto.Lower.CheckerSymmetry Fto.Lower.WeightedListConcrete

inductive Seed : State → Prop where
  | seed0 : Seed (run (Fto.Orbit.frame 0) a0)
  | seed1 : Seed (run (Fto.Orbit.frame 0) a1)
  | seed2 : Seed (run (Fto.Orbit.frame 0) a2)
  | seed3 : Seed (run (Fto.Orbit.frame 0) a3)
  | seed4 : Seed (run (Fto.Orbit.frame 0) a4)
  | seed5 : Seed (run (Fto.Orbit.frame 0) a5)
  | seed6 : Seed (run (Fto.Orbit.frame 0) a6)
  | seed7 : Seed (run (Fto.Orbit.frame 0) a7)
  | seed8 : Seed (run (Fto.Orbit.frame 0) a8)
  | seed9 : Seed (run (Fto.Orbit.frame 0) a9)
  | seed10 : Seed (run (Fto.Orbit.frame 0) a10)
  | seed11 : Seed (run (Fto.Orbit.frame 0) a11)
  | seed12 : Seed (run (Fto.Orbit.frame 0) a12)
  | seed13 : Seed (run (Fto.Orbit.frame 1) a13)
  | seed14 : Seed (run (Fto.Orbit.frame 1) a14)
  | seed15 : Seed (run (Fto.Orbit.frame 1) a15)
  | seed16 : Seed (run (Fto.Orbit.frame 1) a16)
  | seed17 : Seed (run (Fto.Orbit.frame 1) a17)
  | seed18 : Seed (run (Fto.Orbit.frame 1) a18)
  | seed19 : Seed (run (Fto.Orbit.frame 1) a19)
  | seed20 : Seed (run (Fto.Orbit.frame 1) a20)
  | seed21 : Seed (run (Fto.Orbit.frame 1) a21)
  | seed22 : Seed (run (Fto.Orbit.frame 1) a22)
  | seed23 : Seed (run (Fto.Orbit.frame 1) a23)
  | seed24 : Seed (run (Fto.Orbit.frame 1) a24)
  | seed25 : Seed (run (Fto.Orbit.frame 2) a25)
  | seed26 : Seed (run (Fto.Orbit.frame 2) a26)
  | seed27 : Seed (run (Fto.Orbit.frame 2) a27)
  | seed28 : Seed (run (Fto.Orbit.frame 2) a28)
  | seed29 : Seed (run (Fto.Orbit.frame 2) a29)
  | seed30 : Seed (run (Fto.Orbit.frame 2) a30)
  | seed31 : Seed (run (Fto.Orbit.frame 2) a31)
  | seed32 : Seed (run (Fto.Orbit.frame 2) a32)
  | seed33 : Seed (run (Fto.Orbit.frame 2) a33)
  | seed34 : Seed (run (Fto.Orbit.frame 2) a34)
  | seed35 : Seed (run (Fto.Orbit.frame 2) a35)
  | seed36 : Seed (run (Fto.Orbit.frame 2) a36)
  | seed37 : Seed (run (Fto.Orbit.frame 2) a37)
  | seed38 : Seed (run (Fto.Orbit.frame 2) a38)
  | seed39 : Seed (run (Fto.Orbit.frame 2) a39)
  | seed40 : Seed (run (Fto.Orbit.frame 2) a40)
  | seed41 : Seed (run (Fto.Orbit.frame 3) a41)
  | seed42 : Seed (run (Fto.Orbit.frame 3) a42)
  | seed43 : Seed (run (Fto.Orbit.frame 4) a43)
  | seed44 : Seed (run (Fto.Orbit.frame 4) a44)
  | seed45 : Seed (run (Fto.Orbit.frame 4) a45)
  | seed46 : Seed (run (Fto.Orbit.frame 4) a46)
  | seed47 : Seed (run (Fto.Orbit.frame 4) a47)
  | seed48 : Seed (run (Fto.Orbit.frame 4) a48)
  | seed49 : Seed (run (Fto.Orbit.frame 4) a49)
  | seed50 : Seed (run (Fto.Orbit.frame 4) a50)
  | seed51 : Seed (run (Fto.Orbit.frame 4) a51)
  | seed52 : Seed (run (Fto.Orbit.frame 4) a52)
  | seed53 : Seed (run (Fto.Orbit.frame 4) a53)
  | seed54 : Seed (run (Fto.Orbit.frame 4) a54)
  | seed55 : Seed (run (Fto.Orbit.frame 4) a55)
  | seed56 : Seed (run (Fto.Orbit.frame 4) a56)
  | seed57 : Seed (run (Fto.Orbit.frame 4) a57)
  | seed58 : Seed (run (Fto.Orbit.frame 4) a58)
  | seed59 : Seed (run (Fto.Orbit.frame 4) a59)
  | seed60 : Seed (run (Fto.Orbit.frame 4) a60)
  | seed61 : Seed (run (Fto.Orbit.frame 4) a61)
  | seed62 : Seed (run (Fto.Orbit.frame 5) a62)
  | seed63 : Seed (run (Fto.Orbit.frame 5) a63)
  | seed64 : Seed (run (Fto.Orbit.frame 5) a64)
  | seed65 : Seed (run (Fto.Orbit.frame 6) a65)
  | seed66 : Seed (run (Fto.Orbit.frame 6) a66)
  | seed67 : Seed (run (Fto.Orbit.frame 6) a67)
  | seed68 : Seed (run (Fto.Orbit.frame 6) a68)
  | seed69 : Seed (run (Fto.Orbit.frame 6) a69)
  | seed70 : Seed (run (Fto.Orbit.frame 7) a70)
  | seed71 : Seed (run (Fto.Orbit.frame 7) a71)
  | seed72 : Seed (run (Fto.Orbit.frame 8) a72)
  | seed73 : Seed (run (Fto.Orbit.frame 8) a73)
  | seed74 : Seed (run (Fto.Orbit.frame 8) a74)
  | seed75 : Seed (run (Fto.Orbit.frame 8) a75)
  | seed76 : Seed (run (Fto.Orbit.frame 8) a76)
  | seed77 : Seed (run (Fto.Orbit.frame 9) a77)
  | seed78 : Seed (run (Fto.Orbit.frame 9) a78)
  | seed79 : Seed (run (Fto.Orbit.frame 9) a79)
  | seed80 : Seed (run (Fto.Orbit.frame 9) a80)
  | seed81 : Seed (run (Fto.Orbit.frame 9) a81)
  | seed82 : Seed (run (Fto.Orbit.frame 9) a82)
  | seed83 : Seed (run (Fto.Orbit.frame 9) a83)
  | seed84 : Seed (run (Fto.Orbit.frame 9) a84)
  | seed85 : Seed (run (Fto.Orbit.frame 9) a85)
  | seed86 : Seed (run (Fto.Orbit.frame 9) a86)
  | seed87 : Seed (run (Fto.Orbit.frame 10) a87)
  | seed88 : Seed (run (Fto.Orbit.frame 10) a88)
  | seed89 : Seed (run (Fto.Orbit.frame 10) a89)
  | seed90 : Seed (run (Fto.Orbit.frame 10) a90)
  | seed91 : Seed (run (Fto.Orbit.frame 10) a91)
  | seed92 : Seed (run (Fto.Orbit.frame 11) a92)

theorem seedCovered {s : State} (h : Seed s) : Fto.Lower.CheckerSymmetry.covered 23 s := by
  cases h with
  | seed0 => exact ⟨false, covered0⟩
  | seed1 => exact ⟨false, covered1⟩
  | seed2 => exact ⟨false, covered2⟩
  | seed3 => exact ⟨false, covered3⟩
  | seed4 => exact ⟨false, covered4⟩
  | seed5 => exact ⟨false, covered5⟩
  | seed6 => exact ⟨false, covered6⟩
  | seed7 => exact ⟨false, covered7⟩
  | seed8 => exact ⟨false, covered8⟩
  | seed9 => exact ⟨false, covered9⟩
  | seed10 => exact ⟨false, covered10⟩
  | seed11 => exact ⟨false, covered11⟩
  | seed12 => exact ⟨false, covered12⟩
  | seed13 => exact ⟨false, covered13⟩
  | seed14 => exact ⟨false, covered14⟩
  | seed15 => exact ⟨false, covered15⟩
  | seed16 => exact ⟨false, covered16⟩
  | seed17 => exact ⟨false, covered17⟩
  | seed18 => exact ⟨false, covered18⟩
  | seed19 => exact ⟨false, covered19⟩
  | seed20 => exact ⟨false, covered20⟩
  | seed21 => exact ⟨false, covered21⟩
  | seed22 => exact ⟨false, covered22⟩
  | seed23 => exact ⟨false, covered23⟩
  | seed24 => exact ⟨false, covered24⟩
  | seed25 => exact ⟨false, covered25⟩
  | seed26 => exact ⟨false, covered26⟩
  | seed27 => exact ⟨false, covered27⟩
  | seed28 => exact ⟨false, covered28⟩
  | seed29 => exact ⟨false, covered29⟩
  | seed30 => exact ⟨false, covered30⟩
  | seed31 => exact ⟨false, covered31⟩
  | seed32 => exact ⟨false, covered32⟩
  | seed33 => exact ⟨false, covered33⟩
  | seed34 => exact ⟨false, covered34⟩
  | seed35 => exact ⟨false, covered35⟩
  | seed36 => exact ⟨false, covered36⟩
  | seed37 => exact ⟨false, covered37⟩
  | seed38 => exact ⟨false, covered38⟩
  | seed39 => exact ⟨false, covered39⟩
  | seed40 => exact ⟨false, covered40⟩
  | seed41 => exact ⟨false, covered41⟩
  | seed42 => exact ⟨false, covered42⟩
  | seed43 => exact ⟨false, covered43⟩
  | seed44 => exact ⟨false, covered44⟩
  | seed45 => exact ⟨false, covered45⟩
  | seed46 => exact ⟨false, covered46⟩
  | seed47 => exact ⟨false, covered47⟩
  | seed48 => exact ⟨false, covered48⟩
  | seed49 => exact ⟨false, covered49⟩
  | seed50 => exact ⟨false, covered50⟩
  | seed51 => exact ⟨false, covered51⟩
  | seed52 => exact ⟨false, covered52⟩
  | seed53 => exact ⟨false, covered53⟩
  | seed54 => exact ⟨false, covered54⟩
  | seed55 => exact ⟨false, covered55⟩
  | seed56 => exact ⟨false, covered56⟩
  | seed57 => exact ⟨false, covered57⟩
  | seed58 => exact ⟨false, covered58⟩
  | seed59 => exact ⟨false, covered59⟩
  | seed60 => exact ⟨false, covered60⟩
  | seed61 => exact ⟨false, covered61⟩
  | seed62 => exact ⟨false, covered62⟩
  | seed63 => exact ⟨false, covered63⟩
  | seed64 => exact ⟨false, covered64⟩
  | seed65 => exact ⟨false, covered65⟩
  | seed66 => exact ⟨false, covered66⟩
  | seed67 => exact ⟨false, covered67⟩
  | seed68 => exact ⟨false, covered68⟩
  | seed69 => exact ⟨false, covered69⟩
  | seed70 => exact ⟨false, covered70⟩
  | seed71 => exact ⟨false, covered71⟩
  | seed72 => exact ⟨false, covered72⟩
  | seed73 => exact ⟨false, covered73⟩
  | seed74 => exact ⟨false, covered74⟩
  | seed75 => exact ⟨false, covered75⟩
  | seed76 => exact ⟨false, covered76⟩
  | seed77 => exact ⟨false, covered77⟩
  | seed78 => exact ⟨false, covered78⟩
  | seed79 => exact ⟨false, covered79⟩
  | seed80 => exact ⟨false, covered80⟩
  | seed81 => exact ⟨false, covered81⟩
  | seed82 => exact ⟨false, covered82⟩
  | seed83 => exact ⟨false, covered83⟩
  | seed84 => exact ⟨false, covered84⟩
  | seed85 => exact ⟨false, covered85⟩
  | seed86 => exact ⟨false, covered86⟩
  | seed87 => exact ⟨false, covered87⟩
  | seed88 => exact ⟨false, covered88⟩
  | seed89 => exact ⟨false, covered89⟩
  | seed90 => exact ⟨false, covered90⟩
  | seed91 => exact ⟨false, covered91⟩
  | seed92 => exact ⟨false, covered92⟩

theorem closureCovered {s : State} (h : From Seed s) : Fto.Lower.CheckerSymmetry.covered 23 s :=
  coveredFrom (fun _ hs => seedCovered hs) h

end Fto.Lower.WeightedListClosure
