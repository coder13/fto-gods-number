import Fto.Lower.RegionMass
namespace Fto.Lower.TwoRunCap

-- External inputs are the native shortest-distance histogram and opening counts.
def side : List Nat := [1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32]
def left : List Nat := [1,8,96,1248,16128,208208,2687478,34691458,447820066,5780747877,
  74621584437,963262984312,12434412682699]
def right : List Nat := [1,8,96,1248,16128,208208,2687682,34694324,447855880,5781210023,
  74627539741,963339867084,12435405196660]

def raw : Nat → Nat
  | 0 => 1
  | 1 => 8
  | 2 => 96
  | n+3 => 12*(raw (n+2) + raw (n+1))

def tails (p : Nat) : Nat :=
  (side.zipIdx.map fun a => (side.zipIdx.map fun b =>
    if p+a.2+b.2 ≤ 23 then a.1*b.1 else 0).sum).sum
def cap (d : Nat) (f : Nat → Nat) :=
  ((List.range (d+1)).map fun p => f p * tails p).sum
def combined (p : Nat) := left[p]! + right[p]!

set_option maxHeartbeats 2000000
theorem localOnly : cap 11 (fun p => 2*raw p) = 31048363218350267417856 := by decide +kernel
theorem refined : cap 11 combined = 30738405579409853510488 := by decide +kernel
theorem next : cap 12 combined = 96557349887870725376233 := by decide +kernel

theorem outside {r : RegionMass.Region} {m : Nat} (a : RegionMass.HasMass r m)
    (sub : ∀ n, r n → RegionMass.domain n) (bound : m ≤ cap 11 combined) :
    ∃ k, RegionMass.HasMass (fun n => RegionMass.domain n ∧ ¬r n) k ∧
      669727799785026489512 ≤ k := by
  refine ⟨_,RegionMass.subtract RegionMass.population a sub,?_⟩
  rw [refined] at bound
  unfold RegionMass.total
  omega

#print axioms localOnly
#print axioms refined
#print axioms next
#print axioms outside
end Fto.Lower.TwoRunCap
