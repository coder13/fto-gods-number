import GatewayPacked
namespace Fto.Construct23.GatewayPackedControl
open Fto Fto.Construct23.GatewayPacked Fto.Construct23.GatewayKey
set_option maxHeartbeats 30000000
-- route1: 012.345.679.8ab -> 029.145.367.8ab
def rename0 : Fin 12 → Fin 12 := label 205163965067526
theorem check0 : check 149981972606976 [12] 149568797880336 rename0 = true := by decide +kernel
theorem endpoint0 : key (run (rep 149981972606976) [12]) = key (rep 149568797880336) :=
  endpoint _ _ _ _ check0
-- route1: 012.345.67a.89b -> 012.345.67b.89a
def rename1 : Fin 12 → Fin 12 := label 205163983024656
theorem check1 : check 147920388304896 [5] 114935039471616 rename1 = true := by decide +kernel
theorem endpoint1 : key (run (rep 147920388304896) [5]) = key (rep 114935039471616) :=
  endpoint _ _ _ _ check1
-- route2: 012.345.679.8ab -> 012.345.67b.89a
def rename2 : Fin 12 → Fin 12 := label 205163983024656
theorem check2 : check 149981972606976 [0, 13] 114935039471616 rename2 = true := by decide +kernel
theorem endpoint2 : key (run (rep 149981972606976) [0, 13]) = key (rep 114935039471616) :=
  endpoint _ _ _ _ check2
-- route2: 012.345.67a.89b -> 012.345.67b.89a
def rename3 : Fin 12 → Fin 12 := label 205163983024656
theorem check3 : check 147920388304896 [0, 5] 114935039471616 rename3 = true := by decide +kernel
theorem endpoint3 : key (run (rep 147920388304896) [0, 5]) = key (rep 114935039471616) :=
  endpoint _ _ _ _ check3
#print axioms endpoint0
end Fto.Construct23.GatewayPackedControl
