import Fto.Lower.CheckerSymmetry
import Fto.Lower.WeightedExtendedConcrete

namespace Fto.Lower.WeightedExtendedClosure
open Fto Fto.Orbit Fto.Lower.CheckerSymmetry Fto.Lower.WeightedExtendedConcrete

inductive Seed : State → Prop where
  | seed0 : Seed (run (Fto.Orbit.frame 0) u0)
  | seed1 : Seed (run (Fto.Orbit.frame 0) u1)
  | seed2 : Seed (run (Fto.Orbit.frame 0) u2)
  | seed3 : Seed (run (Fto.Orbit.frame 0) u3)
  | seed4 : Seed (run (Fto.Orbit.frame 0) u4)
  | seed5 : Seed (run (Fto.Orbit.frame 0) u5)
  | seed6 : Seed (run (Fto.Orbit.frame 0) u6)
  | seed7 : Seed (run (Fto.Orbit.frame 0) u7)
  | seed8 : Seed (run (Fto.Orbit.frame 0) u8)
  | seed9 : Seed (run (Fto.Orbit.frame 0) u9)
  | seed10 : Seed (run (Fto.Orbit.frame 0) u10)
  | seed11 : Seed (run (Fto.Orbit.frame 0) u11)
  | seed12 : Seed (run (Fto.Orbit.frame 1) u12)
  | seed13 : Seed (run (Fto.Orbit.frame 1) u13)
  | seed14 : Seed (run (Fto.Orbit.frame 1) u14)
  | seed15 : Seed (run (Fto.Orbit.frame 1) u15)
  | seed16 : Seed (run (Fto.Orbit.frame 1) u16)
  | seed17 : Seed (run (Fto.Orbit.frame 2) u17)
  | seed18 : Seed (run (Fto.Orbit.frame 2) u18)
  | seed19 : Seed (run (Fto.Orbit.frame 2) u19)
  | seed20 : Seed (run (Fto.Orbit.frame 2) u20)
  | seed21 : Seed (run (Fto.Orbit.frame 2) u21)
  | seed22 : Seed (run (Fto.Orbit.frame 2) u22)
  | seed23 : Seed (run (Fto.Orbit.frame 2) u23)
  | seed24 : Seed (run (Fto.Orbit.frame 2) u24)
  | seed25 : Seed (run (Fto.Orbit.frame 2) u25)
  | seed26 : Seed (run (Fto.Orbit.frame 2) u26)
  | seed27 : Seed (run (Fto.Orbit.frame 2) u27)
  | seed28 : Seed (run (Fto.Orbit.frame 2) u28)
  | seed29 : Seed (run (Fto.Orbit.frame 2) u29)
  | seed30 : Seed (run (Fto.Orbit.frame 2) u30)
  | seed31 : Seed (run (Fto.Orbit.frame 2) u31)
  | seed32 : Seed (run (Fto.Orbit.frame 2) u32)
  | seed33 : Seed (run (Fto.Orbit.frame 2) u33)
  | seed34 : Seed (run (Fto.Orbit.frame 2) u34)
  | seed35 : Seed (run (Fto.Orbit.frame 2) u35)
  | seed36 : Seed (run (Fto.Orbit.frame 2) u36)
  | seed37 : Seed (run (Fto.Orbit.frame 2) u37)
  | seed38 : Seed (run (Fto.Orbit.frame 2) u38)
  | seed39 : Seed (run (Fto.Orbit.frame 2) u39)
  | seed40 : Seed (run (Fto.Orbit.frame 2) u40)
  | seed41 : Seed (run (Fto.Orbit.frame 2) u41)
  | seed42 : Seed (run (Fto.Orbit.frame 2) u42)
  | seed43 : Seed (run (Fto.Orbit.frame 2) u43)
  | seed44 : Seed (run (Fto.Orbit.frame 2) u44)
  | seed45 : Seed (run (Fto.Orbit.frame 2) u45)
  | seed46 : Seed (run (Fto.Orbit.frame 2) u46)
  | seed47 : Seed (run (Fto.Orbit.frame 2) u47)
  | seed48 : Seed (run (Fto.Orbit.frame 2) u48)
  | seed49 : Seed (run (Fto.Orbit.frame 2) u49)
  | seed50 : Seed (run (Fto.Orbit.frame 2) u50)
  | seed51 : Seed (run (Fto.Orbit.frame 3) u51)
  | seed52 : Seed (run (Fto.Orbit.frame 4) u52)
  | seed53 : Seed (run (Fto.Orbit.frame 4) u53)
  | seed54 : Seed (run (Fto.Orbit.frame 4) u54)
  | seed55 : Seed (run (Fto.Orbit.frame 4) u55)
  | seed56 : Seed (run (Fto.Orbit.frame 4) u56)
  | seed57 : Seed (run (Fto.Orbit.frame 4) u57)
  | seed58 : Seed (run (Fto.Orbit.frame 4) u58)
  | seed59 : Seed (run (Fto.Orbit.frame 4) u59)
  | seed60 : Seed (run (Fto.Orbit.frame 4) u60)
  | seed61 : Seed (run (Fto.Orbit.frame 4) u61)
  | seed62 : Seed (run (Fto.Orbit.frame 4) u62)
  | seed63 : Seed (run (Fto.Orbit.frame 4) u63)
  | seed64 : Seed (run (Fto.Orbit.frame 4) u64)
  | seed65 : Seed (run (Fto.Orbit.frame 4) u65)
  | seed66 : Seed (run (Fto.Orbit.frame 4) u66)
  | seed67 : Seed (run (Fto.Orbit.frame 4) u67)
  | seed68 : Seed (run (Fto.Orbit.frame 4) u68)
  | seed69 : Seed (run (Fto.Orbit.frame 4) u69)
  | seed70 : Seed (run (Fto.Orbit.frame 4) u70)
  | seed71 : Seed (run (Fto.Orbit.frame 4) u71)
  | seed72 : Seed (run (Fto.Orbit.frame 4) u72)
  | seed73 : Seed (run (Fto.Orbit.frame 4) u73)
  | seed74 : Seed (run (Fto.Orbit.frame 4) u74)
  | seed75 : Seed (run (Fto.Orbit.frame 4) u75)
  | seed76 : Seed (run (Fto.Orbit.frame 4) u76)
  | seed77 : Seed (run (Fto.Orbit.frame 4) u77)
  | seed78 : Seed (run (Fto.Orbit.frame 4) u78)
  | seed79 : Seed (run (Fto.Orbit.frame 4) u79)
  | seed80 : Seed (run (Fto.Orbit.frame 4) u80)
  | seed81 : Seed (run (Fto.Orbit.frame 4) u81)
  | seed82 : Seed (run (Fto.Orbit.frame 4) u82)
  | seed83 : Seed (run (Fto.Orbit.frame 4) u83)
  | seed84 : Seed (run (Fto.Orbit.frame 4) u84)
  | seed85 : Seed (run (Fto.Orbit.frame 4) u85)
  | seed86 : Seed (run (Fto.Orbit.frame 4) u86)
  | seed87 : Seed (run (Fto.Orbit.frame 4) u87)
  | seed88 : Seed (run (Fto.Orbit.frame 4) u88)
  | seed89 : Seed (run (Fto.Orbit.frame 4) u89)
  | seed90 : Seed (run (Fto.Orbit.frame 4) u90)
  | seed91 : Seed (run (Fto.Orbit.frame 4) u91)
  | seed92 : Seed (run (Fto.Orbit.frame 4) u92)
  | seed93 : Seed (run (Fto.Orbit.frame 4) u93)
  | seed94 : Seed (run (Fto.Orbit.frame 4) u94)
  | seed95 : Seed (run (Fto.Orbit.frame 4) u95)
  | seed96 : Seed (run (Fto.Orbit.frame 4) u96)
  | seed97 : Seed (run (Fto.Orbit.frame 4) u97)
  | seed98 : Seed (run (Fto.Orbit.frame 4) u98)
  | seed99 : Seed (run (Fto.Orbit.frame 4) u99)
  | seed100 : Seed (run (Fto.Orbit.frame 4) u100)
  | seed101 : Seed (run (Fto.Orbit.frame 4) u101)
  | seed102 : Seed (run (Fto.Orbit.frame 4) u102)
  | seed103 : Seed (run (Fto.Orbit.frame 4) u103)
  | seed104 : Seed (run (Fto.Orbit.frame 4) u104)
  | seed105 : Seed (run (Fto.Orbit.frame 5) u105)
  | seed106 : Seed (run (Fto.Orbit.frame 5) u106)
  | seed107 : Seed (run (Fto.Orbit.frame 5) u107)
  | seed108 : Seed (run (Fto.Orbit.frame 5) u108)
  | seed109 : Seed (run (Fto.Orbit.frame 5) u109)
  | seed110 : Seed (run (Fto.Orbit.frame 5) u110)
  | seed111 : Seed (run (Fto.Orbit.frame 5) u111)
  | seed112 : Seed (run (Fto.Orbit.frame 5) u112)
  | seed113 : Seed (run (Fto.Orbit.frame 5) u113)
  | seed114 : Seed (run (Fto.Orbit.frame 6) u114)
  | seed115 : Seed (run (Fto.Orbit.frame 6) u115)
  | seed116 : Seed (run (Fto.Orbit.frame 6) u116)
  | seed117 : Seed (run (Fto.Orbit.frame 6) u117)
  | seed118 : Seed (run (Fto.Orbit.frame 6) u118)
  | seed119 : Seed (run (Fto.Orbit.frame 6) u119)
  | seed120 : Seed (run (Fto.Orbit.frame 6) u120)
  | seed121 : Seed (run (Fto.Orbit.frame 6) u121)
  | seed122 : Seed (run (Fto.Orbit.frame 6) u122)
  | seed123 : Seed (run (Fto.Orbit.frame 6) u123)
  | seed124 : Seed (run (Fto.Orbit.frame 6) u124)
  | seed125 : Seed (run (Fto.Orbit.frame 7) u125)
  | seed126 : Seed (run (Fto.Orbit.frame 7) u126)
  | seed127 : Seed (run (Fto.Orbit.frame 7) u127)
  | seed128 : Seed (run (Fto.Orbit.frame 7) u128)
  | seed129 : Seed (run (Fto.Orbit.frame 7) u129)
  | seed130 : Seed (run (Fto.Orbit.frame 7) u130)
  | seed131 : Seed (run (Fto.Orbit.frame 7) u131)
  | seed132 : Seed (run (Fto.Orbit.frame 7) u132)
  | seed133 : Seed (run (Fto.Orbit.frame 8) u133)
  | seed134 : Seed (run (Fto.Orbit.frame 8) u134)
  | seed135 : Seed (run (Fto.Orbit.frame 8) u135)
  | seed136 : Seed (run (Fto.Orbit.frame 8) u136)
  | seed137 : Seed (run (Fto.Orbit.frame 8) u137)
  | seed138 : Seed (run (Fto.Orbit.frame 8) u138)
  | seed139 : Seed (run (Fto.Orbit.frame 8) u139)
  | seed140 : Seed (run (Fto.Orbit.frame 8) u140)
  | seed141 : Seed (run (Fto.Orbit.frame 8) u141)
  | seed142 : Seed (run (Fto.Orbit.frame 8) u142)
  | seed143 : Seed (run (Fto.Orbit.frame 8) u143)
  | seed144 : Seed (run (Fto.Orbit.frame 8) u144)
  | seed145 : Seed (run (Fto.Orbit.frame 9) u145)
  | seed146 : Seed (run (Fto.Orbit.frame 9) u146)
  | seed147 : Seed (run (Fto.Orbit.frame 9) u147)
  | seed148 : Seed (run (Fto.Orbit.frame 9) u148)
  | seed149 : Seed (run (Fto.Orbit.frame 9) u149)
  | seed150 : Seed (run (Fto.Orbit.frame 9) u150)
  | seed151 : Seed (run (Fto.Orbit.frame 9) u151)
  | seed152 : Seed (run (Fto.Orbit.frame 9) u152)
  | seed153 : Seed (run (Fto.Orbit.frame 9) u153)
  | seed154 : Seed (run (Fto.Orbit.frame 9) u154)
  | seed155 : Seed (run (Fto.Orbit.frame 9) u155)
  | seed156 : Seed (run (Fto.Orbit.frame 9) u156)
  | seed157 : Seed (run (Fto.Orbit.frame 9) u157)
  | seed158 : Seed (run (Fto.Orbit.frame 9) u158)
  | seed159 : Seed (run (Fto.Orbit.frame 9) u159)
  | seed160 : Seed (run (Fto.Orbit.frame 10) u160)
  | seed161 : Seed (run (Fto.Orbit.frame 10) u161)
  | seed162 : Seed (run (Fto.Orbit.frame 10) u162)
  | seed163 : Seed (run (Fto.Orbit.frame 10) u163)
  | seed164 : Seed (run (Fto.Orbit.frame 10) u164)
  | seed165 : Seed (run (Fto.Orbit.frame 10) u165)
  | seed166 : Seed (run (Fto.Orbit.frame 10) u166)
  | seed167 : Seed (run (Fto.Orbit.frame 10) u167)
  | seed168 : Seed (run (Fto.Orbit.frame 10) u168)
  | seed169 : Seed (run (Fto.Orbit.frame 10) u169)
  | seed170 : Seed (run (Fto.Orbit.frame 10) u170)
  | seed171 : Seed (run (Fto.Orbit.frame 10) u171)
  | seed172 : Seed (run (Fto.Orbit.frame 10) u172)
  | seed173 : Seed (run (Fto.Orbit.frame 10) u173)
  | seed174 : Seed (run (Fto.Orbit.frame 10) u174)
  | seed175 : Seed (run (Fto.Orbit.frame 10) u175)
  | seed176 : Seed (run (Fto.Orbit.frame 10) u176)
  | seed177 : Seed (run (Fto.Orbit.frame 10) u177)
  | seed178 : Seed (run (Fto.Orbit.frame 10) u178)
  | seed179 : Seed (run (Fto.Orbit.frame 10) u179)
  | seed180 : Seed (run (Fto.Orbit.frame 10) u180)
  | seed181 : Seed (run (Fto.Orbit.frame 10) u181)
  | seed182 : Seed (run (Fto.Orbit.frame 10) u182)
  | seed183 : Seed (run (Fto.Orbit.frame 10) u183)
  | seed184 : Seed (run (Fto.Orbit.frame 11) u184)
  | seed185 : Seed (run (Fto.Orbit.frame 11) u185)
  | seed186 : Seed (run (Fto.Orbit.frame 11) u186)
  | seed187 : Seed (run (Fto.Orbit.frame 11) u187)
  | seed188 : Seed (run (Fto.Orbit.frame 11) u188)
  | seed189 : Seed (run (Fto.Orbit.frame 11) u189)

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
  | seed93 => exact ⟨false, covered93⟩
  | seed94 => exact ⟨false, covered94⟩
  | seed95 => exact ⟨false, covered95⟩
  | seed96 => exact ⟨false, covered96⟩
  | seed97 => exact ⟨false, covered97⟩
  | seed98 => exact ⟨false, covered98⟩
  | seed99 => exact ⟨false, covered99⟩
  | seed100 => exact ⟨false, covered100⟩
  | seed101 => exact ⟨false, covered101⟩
  | seed102 => exact ⟨false, covered102⟩
  | seed103 => exact ⟨false, covered103⟩
  | seed104 => exact ⟨false, covered104⟩
  | seed105 => exact ⟨false, covered105⟩
  | seed106 => exact ⟨false, covered106⟩
  | seed107 => exact ⟨false, covered107⟩
  | seed108 => exact ⟨false, covered108⟩
  | seed109 => exact ⟨false, covered109⟩
  | seed110 => exact ⟨false, covered110⟩
  | seed111 => exact ⟨false, covered111⟩
  | seed112 => exact ⟨false, covered112⟩
  | seed113 => exact ⟨false, covered113⟩
  | seed114 => exact ⟨false, covered114⟩
  | seed115 => exact ⟨false, covered115⟩
  | seed116 => exact ⟨false, covered116⟩
  | seed117 => exact ⟨false, covered117⟩
  | seed118 => exact ⟨false, covered118⟩
  | seed119 => exact ⟨false, covered119⟩
  | seed120 => exact ⟨false, covered120⟩
  | seed121 => exact ⟨false, covered121⟩
  | seed122 => exact ⟨false, covered122⟩
  | seed123 => exact ⟨false, covered123⟩
  | seed124 => exact ⟨false, covered124⟩
  | seed125 => exact ⟨false, covered125⟩
  | seed126 => exact ⟨false, covered126⟩
  | seed127 => exact ⟨false, covered127⟩
  | seed128 => exact ⟨false, covered128⟩
  | seed129 => exact ⟨false, covered129⟩
  | seed130 => exact ⟨false, covered130⟩
  | seed131 => exact ⟨false, covered131⟩
  | seed132 => exact ⟨false, covered132⟩
  | seed133 => exact ⟨false, covered133⟩
  | seed134 => exact ⟨false, covered134⟩
  | seed135 => exact ⟨false, covered135⟩
  | seed136 => exact ⟨false, covered136⟩
  | seed137 => exact ⟨false, covered137⟩
  | seed138 => exact ⟨false, covered138⟩
  | seed139 => exact ⟨false, covered139⟩
  | seed140 => exact ⟨false, covered140⟩
  | seed141 => exact ⟨false, covered141⟩
  | seed142 => exact ⟨false, covered142⟩
  | seed143 => exact ⟨false, covered143⟩
  | seed144 => exact ⟨false, covered144⟩
  | seed145 => exact ⟨false, covered145⟩
  | seed146 => exact ⟨false, covered146⟩
  | seed147 => exact ⟨false, covered147⟩
  | seed148 => exact ⟨false, covered148⟩
  | seed149 => exact ⟨false, covered149⟩
  | seed150 => exact ⟨false, covered150⟩
  | seed151 => exact ⟨false, covered151⟩
  | seed152 => exact ⟨false, covered152⟩
  | seed153 => exact ⟨false, covered153⟩
  | seed154 => exact ⟨false, covered154⟩
  | seed155 => exact ⟨false, covered155⟩
  | seed156 => exact ⟨false, covered156⟩
  | seed157 => exact ⟨false, covered157⟩
  | seed158 => exact ⟨false, covered158⟩
  | seed159 => exact ⟨false, covered159⟩
  | seed160 => exact ⟨false, covered160⟩
  | seed161 => exact ⟨false, covered161⟩
  | seed162 => exact ⟨false, covered162⟩
  | seed163 => exact ⟨false, covered163⟩
  | seed164 => exact ⟨false, covered164⟩
  | seed165 => exact ⟨false, covered165⟩
  | seed166 => exact ⟨false, covered166⟩
  | seed167 => exact ⟨false, covered167⟩
  | seed168 => exact ⟨false, covered168⟩
  | seed169 => exact ⟨false, covered169⟩
  | seed170 => exact ⟨false, covered170⟩
  | seed171 => exact ⟨false, covered171⟩
  | seed172 => exact ⟨false, covered172⟩
  | seed173 => exact ⟨false, covered173⟩
  | seed174 => exact ⟨false, covered174⟩
  | seed175 => exact ⟨false, covered175⟩
  | seed176 => exact ⟨false, covered176⟩
  | seed177 => exact ⟨false, covered177⟩
  | seed178 => exact ⟨false, covered178⟩
  | seed179 => exact ⟨false, covered179⟩
  | seed180 => exact ⟨false, covered180⟩
  | seed181 => exact ⟨false, covered181⟩
  | seed182 => exact ⟨false, covered182⟩
  | seed183 => exact ⟨false, covered183⟩
  | seed184 => exact ⟨false, covered184⟩
  | seed185 => exact ⟨false, covered185⟩
  | seed186 => exact ⟨false, covered186⟩
  | seed187 => exact ⟨false, covered187⟩
  | seed188 => exact ⟨false, covered188⟩
  | seed189 => exact ⟨false, covered189⟩

theorem closureCovered {s : State} (h : From Seed s) : Fto.Lower.CheckerSymmetry.covered 23 s :=
  coveredFrom (fun _ hs => seedCovered hs) h

end Fto.Lower.WeightedExtendedClosure
