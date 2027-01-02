import B03Classification
namespace Fto.Construct23.B03TargetSupply
open Fto Fto.Construct23.B03Classification
open Fto.Construct23.B03Predecessors Fto.Construct23.Guard221Symmetry
open Fto.Construct23.B03ClassData
open Fto.Construct23.SymmetryLegalTransfer
set_option maxRecDepth 100000
set_option maxHeartbeats 0
private def packed (n : Nat) : State := fun i => (n >>> (8*i.val)) % 256
def root : State := packed 0x2a28272b2728262425272b2a282a2b292524242629252926202122231a1b18191e1f1c1d070206050401030002070104050600030705030106020400
def baseCode : Fin 5 → Nat := fun j =>
  (#[0x282a2b27282b24252628272a2a272b252926242425262929192221201d1a1b18231e1f1c030107050300040100060204020701040305060006050702,0x2b27282a2b282926252b2a27272a282624252929262524241d232021191f1e1c221b1a18040006020401030001070503050600030402070107020605,0x27272828272a252926282a2b2a2b2b24262924292524252618201f221d1e1c23211a1b19060204000702060501070503020701040600030504010300,0x28282727282b242629272b2a2b2a2a2529262526242524291d221b20181a1921231e1f1c040006020300040105030107000305060402070106050702,0x2b2b2a2a2b282925242a282728272726242526252926292419231e211c1f1d20221b1a18030107050401030002040006010402070305060007020605] : Array Nat).getD j.val 0
def baseState (j : Fin 5) : State := packed (baseCode j)
def baseWord (j : Fin 5) : List Move :=
  (#[[7,6,3,15,1,15,5,11,1,10,0,13,11,9,3,4,9,2,9,6,0],[10,1,3,8,12,1,14,7,0,3,12,8,14,3,14,13,0,11,6,11,15],[6,5,6,8,11,5,12,7,0,6,11,8,12,6,12,10,0,14,4,14,15],[5,9,11,14,7,9,14,8,11,15,12,11,2,15,5,2,4,5,7,12,3],[13,9,11,15,13,6,12,10,1,15,14,5,14,4,7,0,1,13,10,4,5]] : Array (List Move)).getD j.val []
def baseFrame (j : Fin 5) : Fin 12 :=
  (#[1,2,3,4,4] : Array (Fin 12)).getD j.val 0
structure Receipt where
  headWord : List Move
  base : Fin 5
  sym : Symmetry.Index
  selectSym : Symmetry.Index
  slice : Fin 24
def receipt (i : Fin 80) : Receipt :=
  (#[⟨[0,4],0,(10,24),(7,21),12⟩,
    ⟨[1,3],0,(10,18),(7,43),12⟩,
    ⟨[2,6],0,(10,5),(7,23),12⟩,
    ⟨[3,1],0,(10,41),(7,42),12⟩,
    ⟨[4,0],0,(10,22),(7,19),12⟩,
    ⟨[5,7],0,(10,16),(7,33),12⟩,
    ⟨[6,2],0,(10,31),(7,7),12⟩,
    ⟨[7,5],0,(10,17),(7,26),12⟩,
    ⟨[8,14],0,(2,26),(7,8),12⟩,
    ⟨[9,15],0,(2,42),(7,14),12⟩,
    ⟨[10,12],0,(2,7),(7,20),12⟩,
    ⟨[11,13],0,(2,43),(7,9),12⟩,
    ⟨[12,10],0,(2,33),(7,1),12⟩,
    ⟨[13,11],0,(2,19),(7,32),12⟩,
    ⟨[14,8],0,(2,23),(7,6),12⟩,
    ⟨[15,9],0,(2,21),(7,25),12⟩,
    ⟨[0,6],1,(10,1),(7,30),12⟩,
    ⟨[1,7],1,(10,6),(7,29),12⟩,
    ⟨[2,4],1,(10,25),(7,36),12⟩,
    ⟨[3,5],1,(10,8),(7,27),12⟩,
    ⟨[4,2],1,(10,20),(7,12),12⟩,
    ⟨[5,3],1,(10,9),(7,44),12⟩,
    ⟨[6,0],1,(10,14),(7,38),12⟩,
    ⟨[7,1],1,(10,32),(7,28),12⟩,
    ⟨[8,12],1,(2,3),(7,35),12⟩,
    ⟨[9,11],1,(2,10),(7,46),12⟩,
    ⟨[10,14],1,(2,45),(7,11),12⟩,
    ⟨[11,9],1,(2,13),(7,34),12⟩,
    ⟨[12,8],1,(2,15),(7,37),12⟩,
    ⟨[13,15],1,(2,39),(7,4),12⟩,
    ⟨[14,10],1,(2,40),(7,0),12⟩,
    ⟨[15,13],1,(2,47),(7,2),12⟩,
    ⟨[0,9],2,(10,34),(2,2),12⟩,
    ⟨[1,8],2,(10,37),(2,0),12⟩,
    ⟨[2,13],2,(10,2),(2,34),12⟩,
    ⟨[3,12],2,(10,35),(2,11),12⟩,
    ⟨[4,11],2,(10,46),(2,4),12⟩,
    ⟨[5,10],2,(10,0),(2,37),12⟩,
    ⟨[6,15],2,(10,4),(2,46),12⟩,
    ⟨[7,14],2,(10,11),(2,35),12⟩,
    ⟨[8,5],2,(2,28),(2,28),12⟩,
    ⟨[9,2],2,(2,12),(2,38),12⟩,
    ⟨[10,1],2,(2,27),(2,27),12⟩,
    ⟨[11,6],2,(2,36),(2,36),12⟩,
    ⟨[12,7],2,(2,29),(2,44),12⟩,
    ⟨[13,0],2,(2,38),(2,12),12⟩,
    ⟨[14,3],2,(2,44),(2,29),12⟩,
    ⟨[15,4],2,(2,30),(2,30),12⟩,
    ⟨[0,10],3,(10,24),(2,25),12⟩,
    ⟨[1,13],3,(10,18),(2,6),12⟩,
    ⟨[2,8],3,(10,5),(2,9),12⟩,
    ⟨[3,15],3,(10,41),(2,20),12⟩,
    ⟨[4,14],3,(10,22),(2,32),12⟩,
    ⟨[5,9],3,(10,16),(2,1),12⟩,
    ⟨[6,12],3,(10,31),(2,14),12⟩,
    ⟨[7,11],3,(10,17),(2,8),12⟩,
    ⟨[8,2],3,(2,26),(2,26),12⟩,
    ⟨[9,5],3,(2,42),(2,7),12⟩,
    ⟨[10,0],3,(2,7),(2,42),12⟩,
    ⟨[11,7],3,(2,43),(2,23),12⟩,
    ⟨[12,6],3,(2,33),(2,33),12⟩,
    ⟨[13,1],3,(2,19),(2,19),12⟩,
    ⟨[14,4],3,(2,23),(2,43),12⟩,
    ⟨[15,3],3,(2,21),(2,21),12⟩,
    ⟨[0,13],4,(10,1),(2,5),12⟩,
    ⟨[1,10],4,(10,6),(2,24),12⟩,
    ⟨[2,9],4,(10,25),(2,18),12⟩,
    ⟨[3,14],4,(10,8),(2,31),12⟩,
    ⟨[4,15],4,(10,20),(2,22),12⟩,
    ⟨[5,8],4,(10,9),(2,16),12⟩,
    ⟨[6,11],4,(10,14),(2,17),12⟩,
    ⟨[7,12],4,(10,32),(2,41),12⟩,
    ⟨[8,1],4,(2,3),(2,3),12⟩,
    ⟨[9,0],4,(2,10),(2,10),12⟩,
    ⟨[10,5],4,(2,45),(2,39),12⟩,
    ⟨[11,4],4,(2,13),(2,15),12⟩,
    ⟨[12,3],4,(2,15),(2,13),12⟩,
    ⟨[13,2],4,(2,39),(2,45),12⟩,
    ⟨[14,7],4,(2,40),(2,40),12⟩,
    ⟨[15,6],4,(2,47),(2,47),12⟩] : Array Receipt).getD i.val ⟨[],0,(0,0),(0,0),0⟩

theorem base_replay (j : Fin 5) :
    run (baseState j) (baseWord j) =
      (fun i => solved (Fin.ofNat 60 (readSite (frameRow (baseFrame j).val) i))) := by
  funext i
  exact (by decide +kernel : ∀ j : Fin 5, ∀ i : Site,
    run (baseState j) (baseWord j) i =
      solved (Fin.ofNat 60 (readSite (frameRow (baseFrame j).val) i))) j i

theorem base_bound (j : Fin 5) : legal (baseState j) ∧ within (baseState j) 21 := by
  have hg : goal (run (baseState j) (baseWord j)) := ⟨baseFrame j, base_replay j⟩
  have hl := legal_run (goal_legal hg) (ArrivalUnion.back (baseWord j))
  rw [ArrivalUnion.undo] at hl
  exact ⟨hl, baseWord j, (by decide +kernel : ∀ j, (baseWord j).length ≤ 21) j, hg⟩

-- Literal full-site correspondence, including the transported corners.
theorem receipt_replay (j : Fin 80) :
    run root (receipt j).headWord = Symmetry.act (receipt j).sym (baseState (receipt j).base) := by
  funext i
  exact (by decide +kernel : ∀ j : Fin 80, ∀ i : Site,
    run root (receipt j).headWord i =
      Symmetry.act (receipt j).sym (baseState (receipt j).base) i) j i

theorem target_bound (j : Fin 80) : within (run root (receipt j).headWord) 21 := by
  rw [receipt_replay]
  exact Symmetry.expand (Symmetry.legal_labels (base_bound _).1) (base_bound _).2 _


theorem prefix_cost : ∀ j : Fin 80, (receipt j).headWord.length ≤ 2 := by
  decide +kernel

theorem target_selected (j : Fin 80) :
    sliceMatch (nativeSlices (receipt j).slice)
      (Symmetry.act (receipt j).selectSym (run root (receipt j).headWord)) := by
  unfold sliceMatch
  exact (by decide +kernel : ∀ j : Fin 80, ∀ i : Fin 12,
    Symmetry.act (receipt j).selectSym (run root (receipt j).headWord)
        (GuardSideCodec.slot false i) =
      (nativeSlices (receipt j).slice).colors i) j

theorem root_legal : legal root := by
  have h := (SymmetryLegalTransfer.paired_transfer
    (base_bound (receipt 0).base).1 (receipt 0).sym 21).1
  rw [← receipt_replay] at h
  have h' := legal_run h (ArrivalUnion.back (receipt 0).headWord)
  rw [ArrivalUnion.undo] at h'
  exact h'

-- A small physical projection separates all 80 supplied targets.
def tag (s : State) : Nat :=
  s 8 + 64*s 46 + 4096*s 19 + 262144*s 0 + 16777216*s 6 + 1073741824*s 1
def tagCode (j : Fin 80) : Nat :=
  (#[4379396614,4294986183,3306441350,4328540871,6526355972,4311771588,7600355971,4378884739,7600634307,4328536707,4379142791,4378872515,6527675012,4311759363,3305130435,4294998662,4379142659,4311759495,7600618115,4294998467,3305130630,4328553091,6527666883,4378880644,3306441158,4311763398,4379404932,4378872323,7600360071,4294986439,6526368388,4328536771,6527666695,7600359943,3254794758,3256109767,7533513220,6442478023,4295260807,4312287875,7516481987,3305138822,6526364295,4312033795,3239340675,6477330947,4329065155,7516748420,6526368260,4328553159,7600355782,4294998723,4379409028,4378884550,3306441351,4311771651,3305126340,4294998726,6527675076,4311771652,4379134599,4378868420,7600622212,4328553155,6477331139,3305400964,3254794886,3255061187,7550302851,3221518787,4328802819,3238292103,7516473799,7601408518,6442482116,7534299652,3222555335,7551072966,4295518851,7517522563] : Array Nat).getD j.val 0

theorem tag_replay (j : Fin 80) :
    tag (run root (receipt j).headWord) = tagCode j := by
  exact (by decide +kernel : ∀ j : Fin 80,
    tag (run root (receipt j).headWord) = tagCode j) j

theorem targets_distinct :
    Function.Injective (fun j : Fin 80 => run root (receipt j).headWord) := by
  intro i j h
  have ht : tagCode i = tagCode j :=
    (tag_replay i).symm.trans ((congrArg tag h).trans (tag_replay j))
  have hi : ∀ i j : Fin 80, tagCode i = tagCode j → i = j := by decide +kernel
  exact hi i j ht

#print axioms targets_distinct
#print axioms target_selected
#print axioms target_bound
end Fto.Construct23.B03TargetSupply
