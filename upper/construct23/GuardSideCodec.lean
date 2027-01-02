import GuardPatternTransfer

/-! Compact physical checker for the side-partition receipts. -/
namespace Fto.Construct23.GuardSideCodec
open Fto Fto.Construct23.GuardPatternTransfer

def slot (side : Bool) (i : Fin 12) : Site :=
  Fin.ofNat 60 ((if side then [36,37,38,39,40,41,42,43,44,51,52,53]
    else [45,46,47,48,49,50,54,55,56,57,58,59] : List Nat).getD i.val 0)

private def rows (side : Bool) : List Nat :=
  if side then [205163983024386,205163981918736,205159453176336,197192519527056,205162039096341,186609724305936,18255680123496,134708266119696,205163983024161,205163980997136,205155678302736,195818138411856,205163407226391,171147842040336,114969585922746,64088266273296] else [205162888308576,193687835980821,74330773291536,205163983024386,205163981918736,134694575551131,205159453176336,186609724305936,205162558026576,199322822129946,114982521643536,205163983024161,205163980997136,11105549431431,205155678302736,171147842040336]

def idx (side : Bool) (m : Move) (i : Fin 12) : Fin 12 :=
  Fin.ofNat 12 ((((rows side).getD m.val 0) >>> (4*i.val)) % 16)

theorem idx_correct : ∀ side m i, src m (slot side i) = slot side (idx side m i) := by
  decide +kernel

def idxWord (side : Bool) : List Move → Fin 12 → Fin 12
  | [], i => i
  | m :: w, i => idx side m (idxWord side w i)

theorem idxWord_correct (side : Bool) (w : List Move) (i : Fin 12) :
    pull w (slot side i) = slot side (idxWord side w i) := by
  induction w generalizing i with
  | nil => rfl
  | cons m w ih =>
    change src m (pull w (slot side i)) = _
    rw [ih]
    exact idx_correct side m _

def label (code : Nat) (i : Fin 12) : Fin 4 :=
  Fin.ofNat 4 ((code >>> (2*i.val)) % 4)

def rename (code : Nat) (i : Fin 4) : Fin 4 :=
  Fin.ofNat 4 ((code >>> (2*i.val)) % 4)

structure Entry where
  side : Bool
  word : List Move
  source : Nat
  target : Nat
  ren : Nat
deriving Inhabited

def check (e : Entry) : Bool :=
  decide ((∀ i : Fin 12, label e.source (idxWord e.side e.word i) =
    rename e.ren (label e.target i)) ∧ (∀ i j : Fin 4, rename e.ren i = rename e.ren j → i = j))

theorem check_sound (e : Entry) (h : check e = true)
    (s : State) (hs : pattern (slot e.side) (fun i => (label e.source i).val) s) :
    pattern (slot e.side) (fun i => (label e.target i).val) (run s e.word) := by
  obtain ⟨he,hi⟩ : (∀ i : Fin 12, label e.source (idxWord e.side e.word i) =
      rename e.ren (label e.target i)) ∧ (∀ i j : Fin 4, rename e.ren i = rename e.ren j → i = j) :=
    of_decide_eq_true h
  apply pattern_run (slot e.side) _ _ s e.word (idxWord e.side e.word)
    (idxWord_correct e.side e.word) _ hs
  intro i j
  constructor
  · intro eq
    apply congrArg Fin.val
    apply hi
    rw [← he i, ← he j]
    exact Fin.ext eq
  · intro eq
    have q : label e.target i = label e.target j := Fin.ext eq
    exact congrArg Fin.val ((he i).trans ((congrArg (rename e.ren) q).trans (he j).symm))

#print axioms idx_correct
#print axioms check_sound
end Fto.Construct23.GuardSideCodec
