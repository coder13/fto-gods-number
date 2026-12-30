import Fto.Unshuffle

namespace Fto.Physical.ProductGraph.Unshuffle

set_option maxHeartbeats 60000000
set_option maxRecDepth 8192

/- Stable partitions by the 3-subset in increasing bitmask (colex) order.
The first 20 and 84 rows serve the smaller layers. Each row contains twelve
nibbles, a parity bit, and a decreasing neighbour with its swap position.
Regenerate the literal below using Python 3:

from itertools import combinations
masks = sorted(sum(1 << j for j in t) for t in combinations(range(12), 3))
table = 0
for a, m in enumerate(masks):
    order = sorted(range(12), key=lambda j: 1 - ((m >> j) & 1))
    pick = sum(order.index(j) << (4*j) for j in range(12))
    sign = (sum(order[:3]) - 3) % 2
    i = next((j for j in range(11) if (m >> j) & 3 == 2), 0)
    b = masks.index(m ^ (3 << i)) if a else 0
    table |= (pick | sign << 48 | b << 49 | i << 57) << (64*a)
print(hex(table))
-/
private def table : Nat := 0x11b5210ba98765430fb221b0a98765430db121ba098765430bae21ba9087654309ad21ba9807654307aa21ba9870654305a921ba9876054303a621ba9876504301a521ba98765403139221ba987654300fa12b10a98765430d9e2b1a098765430b9d2b1a90876543099a2b1a9807654307992b1a9870654305962b1a9876054303952b1a9876504301922b1a9876540311832b1a987654300d8f2ba1098765430b8c2ba190876543098b2ba19807654307882ba19870654305872ba19876054303842ba19876504301832ba1987654030f742ba1987654300b7f2ba910876543097c2ba918076543077b2ba91870654305782ba91876054303772ba91876504301742ba9187654030d692ba91876543009712ba981076543076e2ba981706543056d2ba981760543036a2ba98176504301692ba9817654030b5e2ba98176543007652ba98710654305622ba98716054303612ba987165043015e2ba98716540309572ba987165430055b2ba98761054303582ba98761504301572ba98761540307502ba98761543003532ba98765104301502ba987651403054d2ba987651430014d2ba987654103034a2ba98765413014f12ba9876543100f46b210a98765430d45b21a098765430b42b21a908765430941b21a98076543073eb21a98706543053db21a98760543033ab21a987650430139b21a987654031128b21a987654300d34b2a1098765430b33b2a1908765430930b2a198076543072fb2a198706543052cb2a198760543032bb2a1987650430128b2a1987654030f1bb2a1987654300b24b2a9108765430923b2a9180765430720b2a918706543051fb2a918760543031cb2a918765043011bb2a9187654030d0eb2a9187654300916b2a9810765430715b2a9817065430512b2a9817605430311b2a981765043010eb2a9817654030b05b2a981765430070ab2a9871065430509b2a9871605430306b2a9871650430105b2a98716540308fcb2a9871654300500b2a98761054302ffb2a98761504300fcb2a98761540306f7b2a98761543002f8b2a98765104300f7b2a98765140304f2b2a98765143000f2b2a98765410302f1b2a98765413012a8b2a9876543100cedba21098765430aeaba219087654308e9ba219807654306e6ba219870654304e5ba219876054302e2ba219876504300e1ba21987654030ed2ba21987654300addba291087654308daba291807654306d9ba291870654304d6ba291876054302d5ba291876504300d2ba29187654030cc7ba291876543008cfba298107654306ccba298170654304cbba298176054302c8ba298176504300c7ba29817654030abcba298176543006c3ba298710654304c0ba298716054302bfba298716504300bcba298716540308b5ba298716543004b9ba298761054302b6ba298761504300b5ba298761540306aeba298761543002b1ba298765104300aeba298765140304abba298765143000abba298765410302a8ba29876541301071ba29876543100aa4ba921087654308a3ba921807654306a0ba9218706543049fba9218760543029cba9218765043009bba92187654030c8eba92187654300896ba92810765430695ba92817065430492ba92817605430291ba9281765043008eba92817654030a85ba9281765430068aba92871065430489ba92871605430286ba92871650430085ba9287165403087cba92871654300480ba9287610543027fba9287615043007cba92876154030677ba92876154300278ba92876510430077ba92876514030472ba92876514300072ba92876541030271ba92876541300e46ba9287654310086dba9821076543066aba98217065430469ba98217605430266ba98217650430065ba98217654030a5aba98217654300661ba9827106543045eba9827160543025dba9827165043005aba98271654030853ba98271654300457ba98276105430254ba98276150430053ba9827615403064cba9827615430024fba9827651043004cba98276514030449ba98276514300049ba98276541030246ba98276541300c29ba98276543100642ba98721065430441ba9872160543023eba9872165043003dba98721654030834ba98721654300438ba98726105430237ba98726150430034ba9872615403062fba98726154300230ba9872651043002fba9872651403042aba9872651430002aba98726541030229ba98726541300a14ba98726543100425ba98762105430222ba98762150430021ba9876215403061aba9876215430021dba9876251043001aba98762514030417ba98762514300017ba98762541030214ba98762541300809ba98762543100210ba9876521043000fba9876521403040aba9876521430000aba98765241030209ba98765241300602ba98765243100005ba98765421030202ba98765421300401ba98765423100000ba9876543210

variable {n r : Nat}

private def rowData (a : Fin r) := Nat.shiftRight table (Nat.mul 64 a.val)
private def pick (n : Nat) (a : Fin r) (j : Fin (n+3)) : Fin (n+3) :=
  Fin.ofNat (n+3) (Nat.mod (Nat.shiftRight (rowData a) (Nat.mul 4 j.val)) 16)
private def sign (a : Fin r) := Nat.mod (Nat.shiftRight (rowData a) 48) 2 == 1

/-- Change of colex rank when the k-th selected slot moves from i to i+1. -/
private def delta (i k : Nat) :=
  if k = 0 then 1 else if k = 1 then i else i * (i-1) / 2

variable [NeZero r] [NeZero (n-1)]

private def witness (n : Nat) [NeZero (n-1)] (a : Fin r) (i : Fin (n+2)) :
    Fin r × Option (Fin 2) × Option (Fin (n-1)) :=
  let x := (pick n a ⟨i.val,by omega⟩).val
  let y := (pick n a ⟨i.val+1,by omega⟩).val
  if x < 3 then
    if y < 3 then (a,some (Fin.ofNat 2 x),none)
    else (Fin.ofNat r (a.val + delta i.val x),none,none)
  else if y < 3 then (Fin.ofNat r (a.val - delta i.val y),none,none)
  else (a,none,some (Fin.ofNat (n-1) (x-3)))

private def pushOK (n r : Nat) [NeZero r] [NeZero (n-1)] :=
  ∀ (a : Fin r) (i : Fin (n+2)),
    let t := witness n a i
    (sign t.1 ^^ t.2.1.isSome ^^ t.2.2.isSome) = (!sign a) ∧
    ∀ j, pick n a (swap (n+3) i j) =
      concat (fun k => (⟨(optSwap 3 t.2.1 k).val,by omega⟩ : Fin (n+3)))
        (fun k => ⟨(optSwap n t.2.2 k).val + 3,by omega⟩) (pick n t.1 j)

private def downOK (n r : Nat) [NeZero r] :=
  ∀ a : Fin r, a.val ≠ 0 →
    let b := Fin.ofNat r ((rowData a >>> 49) % 256)
    let i := Fin.ofNat (n+2) ((rowData a >>> 57) % 16)
    b.val < a.val ∧ sign a = (!sign b) ∧ ∀ j, pick n a j = pick n b (swap (n+3) i j)

private def checked (hp : pushOK n r) (hd : downOK n r)
    (hz : ∀ a : Fin r, a.val = 0 → sign a = false ∧ ∀ j, pick n a j = j) : Layer n r where
  pick := pick n
  sign := sign
  step a i := ⟨_,_,_,hp a i⟩
  base := hz
  down a h := ⟨_,_,hd a h⟩

def six : Layer 3 20 := checked (by unfold pushOK; decide +kernel)
  (by unfold downOK; decide +kernel) (by decide +kernel)

def nine : Layer 6 84 := checked (by unfold pushOK; decide +kernel)
  (by unfold downOK; decide +kernel) (by decide +kernel)

def twelve : Layer 9 220 := checked (by unfold pushOK; decide +kernel)
  (by unfold downOK; decide +kernel) (by decide +kernel)

end Fto.Physical.ProductGraph.Unshuffle
