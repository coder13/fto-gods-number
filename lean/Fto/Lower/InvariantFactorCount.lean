import Fto.Model

/-! Arithmetic for the frozen nested-factor census. The histograms are
native computational inputs, and their interpretation is a separate obligation. -/
namespace Fto.Lower.InvariantFactorCount

def count (a b c : List (Nat × Nat)) : Nat :=
  (a.map fun x => (b.map fun y => (c.map fun z =>
    if x.1 + y.1 + z.1 ≤ 23 then x.2 * y.2 * z.2 else 0).sum).sum).sum

def edge : List (Nat × Nat) := [(0, 1), (1, 16), (2, 160), (3, 1408), (4, 11712), (5, 90912), (6, 644756), (7, 4070826), (8, 21433009), (9, 76410122), (10, 109897795), (11, 26611502), (12, 328215), (13, 366)]
def center : List (Nat × Nat) := [(0, 1), (10, 4716), (11, 6352), (12, 84968), (13, 69504), (14, 824446), (15, 713246), (16, 7919942)]
def corner : List (Nat × Nat) := [(0, 1), (9, 16), (18, 208)]

theorem total : count edge center corner = 179289333199886 := by
  decide +kernel

theorem quotient_bound : (count edge center corner + 575) / 576 = 311266203473 := by
  decide +kernel

def fibreCenter : List (Nat × Nat) := [(0, 1), (4, 96), (5, 96), (6, 2208), (7, 5078), (8, 46814), (9, 105824), (10, 1333126), (11, 5741136), (12, 51852), (13, 52056), (14, 697826), (15, 649336), (16, 7566222)]

theorem fibre_total : count edge fibreCenter corner = 1884233353606546 := by
  decide +kernel

theorem fibre_quotient_bound : (count edge fibreCenter corner + 575) / 576 = 3271238461123 := by
  decide +kernel

def joint : List (Nat × Nat) := [(0, 1), (4, 96), (5, 96), (6, 2208), (7, 5078), (8, 46814), (9, 105840), (10, 1334947), (11, 5743649), (12, 3994118), (13, 71040), (14, 825982), (15, 748574), (16, 8000966), (17, 748618), (18, 1692576), (19, 21355578), (20, 91888083), (21, 63898007), (22, 1130685), (23, 13193012)]

def countTwo (a b : List (Nat × Nat)) : Nat :=
  (a.map fun x => (b.map fun y =>
    if x.1 + y.1 ≤ 23 then x.2 * y.2 else 0).sum).sum

theorem joint_total : countTwo edge joint = 2848252556142769 := by
  decide +kernel

theorem joint_quotient_bound : (countTwo edge joint + 575) / 576 = 4944882909971 := by
  decide +kernel

-- Equal-edge half-pair multiplicities deliberately overcount middle states.
def pairs : List (Nat × Nat) := [(0, 1), (2, 16), (4, 688), (5, 960), (6, 29184), (7, 80640), (8, 877248), (9, 3056256), (10, 22382784), (11, 80647296), (12, 349126944)]

theorem architecture_cap :
    count edge pairs corner + count edge center corner = 109371154792031806 := by
  decide +kernel

theorem architecture_fraction :
    (count edge pairs corner + count edge center corner) * 5000 <
      654336112126691174304 := by
  decide +kernel

def pairs14 : List (Nat × Nat) := [(0, 1), (2, 16), (4, 688), (5, 960), (6, 29184), (7, 97344), (8, 1195200), (9, 4576704), (10, 37249728), (11, 161412864), (12, 1034888064), (13, 4325176608), (14, 17507809584)]

theorem cap14 : count edge pairs14 corner + count edge center corner = 3013516269949948126 := by
  decide +kernel

theorem fraction14 : (count edge pairs14 corner + count edge center corner) * 30 < 654336112126691174304 := by
  decide +kernel

def pairs16 : List (Nat × Nat) := [(0, 1), (2, 16), (4, 688), (5, 960), (6, 29184), (7, 97344), (8, 1408512), (9, 6029568), (10, 51834048), (11, 242042880), (12, 1724819904), (13, 8652365568), (14, 52356995664), (15, 240010136736), (16, 951756161616)]

theorem cap16 : count edge pairs16 corner + count edge center corner = 18587459104305564142 := by
  decide +kernel

theorem fraction16 : (count edge pairs16 corner + count edge center corner) * 30 < 654336112126691174304 := by
  decide +kernel

#print axioms architecture_cap
#print axioms architecture_fraction
#print axioms joint_total
#print axioms joint_quotient_bound
#print axioms fibre_total
#print axioms fibre_quotient_bound
#print axioms total
#print axioms quotient_bound
end Fto.Lower.InvariantFactorCount
