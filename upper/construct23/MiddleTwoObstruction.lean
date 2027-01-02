import PhysicalRunDecomposition

/-! A concrete obstruction to replacing all raw triples by a triple
    whose middle word has one turn at no greater price. -/
namespace Fto.Construct23.MiddleTwoObstruction
open Fto Fto.Construct23.B03SegmentSupply Fto.Construct23.ShortRunGenerator
open Fto.Construct23.PhysicalRunDecomposition Fto.Construct23.PricedTripleRoute
open Fto.Construct23.MultiRunRecognition
set_option maxRecDepth 100000
set_option maxHeartbeats 16000000

private local instance (xs : List Move) (p : Move → Prop) [DecidablePred p] :
    Decidable (∀ x ∈ xs, p x) := List.decidableBAll p xs

private def view (s : State) := (s 24, s 27)
private def goalView := view (run solved [0,3,4,0])

/-- Two physical sites separate the four-turn example from every
    three-run spelling with a one-turn middle and total cost ≤4. -/
private theorem separated : ∀ d : Bool,
    (∀ a ∈ alphabet d, ∀ b ∈ alphabet (!d), ∀ c ∈ alphabet d,
      view (run solved [a,b,c]) ≠ goalView) ∧
    (∀ a ∈ alphabet d, ∀ b ∈ alphabet (!d), ∀ c ∈ alphabet d,
      ∀ e ∈ alphabet d, view (run solved [a,b,c,e]) ≠ goalView) ∧
    (∀ a ∈ alphabet d, ∀ e ∈ alphabet d, ∀ b ∈ alphabet (!d),
      ∀ c ∈ alphabet d, view (run solved [a,e,b,c]) ≠ goalView) := by
  intro d
  cases d <;> decide +kernel

private theorem member (d : Bool) (w : List Move)
    (hw : ∀ m ∈ w, board m = d) : ∀ m ∈ w, m ∈ alphabet d := by
  have h : ∀ (d : Bool) (m : Move), board m = d → m ∈ alphabet d := by
    decide +kernel
  exact fun m hm => h d m (hw m hm)

private theorem nonempty_shape (w : List Move) (hn : w ≠ []) :
    (∃ a, w = [a]) ∨ (∃ a b, w = [a,b]) ∨ 3 ≤ w.length := by
  cases w with
  | nil => contradiction
  | cons a w =>
    cases w with
    | nil => exact Or.inl ⟨a,rfl⟩
    | cons b w =>
      cases w with
      | nil => exact Or.inr (Or.inl ⟨a,b,rfl⟩)
      | cons c w => exact Or.inr (Or.inr (by simp))

theorem no_one_turn_middle (a b c : Segment) (hp : proper [a,b,c])
    (hb : b.2.length = 1) (hc : (a.2 ++ b.2 ++ c.2).length ≤ 4) :
    run solved (a.2 ++ b.2 ++ c.2) ≠ run solved [0,3,4,0] := by
  have hbc : proper [b,c] := hp.2.2.2
  have hcc : proper [c] := hbc.2.2.2
  have ha := member a.1 a.2 hp.2.1
  have hb' := member b.1 b.2 hbc.2.1
  have hc' := member c.1 c.2 hcc.2.1
  have hab : b.1 = !a.1 := by
    have h : b.1 ≠ a.1 := by
      intro he
      exact hp.2.2.1 (by simp [he])
    cases ea : a.1 <;> cases eb : b.1 <;> simp_all
  have hac : c.1 = a.1 := by
    have h : c.1 ≠ b.1 := by
      intro he
      exact hbc.2.2.1 (by simp [he])
    cases ea : a.1 <;> cases eb : b.1 <;> cases ec : c.1 <;> simp_all
  obtain ⟨bb,hbb⟩ : ∃ m, b.2 = [m] := by
    cases he : b.2 with
    | nil => simp [he] at hb
    | cons m w =>
      have hw : w = [] := List.eq_nil_of_length_eq_zero (by simpa [he] using hb)
      exact ⟨m,by simp [hw]⟩
  have hba : bb ∈ alphabet (!a.1) := by
    rw [← hab]
    exact hb' bb (by simp [hbb])
  rcases nonempty_shape a.2 hp.1 with ⟨aa,haa⟩ | ⟨aa,ab,haa⟩ | hlong
  · rcases nonempty_shape c.2 hcc.1 with ⟨cc,hcc'⟩ | ⟨cc,cd,hcc'⟩ | hlong
    · intro he
      have hh := (separated a.1).1 aa (ha aa (by simp [haa])) bb hba
        cc (by rw [← hac]; exact hc' cc (by simp [hcc']))
      apply hh
      simpa [goalView, haa, hbb, hcc'] using congrArg view he
    · intro he
      have hh := (separated a.1).2.1 aa (ha aa (by simp [haa])) bb hba
        cc (by rw [← hac]; exact hc' cc (by simp [hcc']))
        cd (by rw [← hac]; exact hc' cd (by simp [hcc']))
      apply hh
      simpa [goalView, haa, hbb, hcc'] using congrArg view he
    · simp only [List.length_append, haa, hbb, List.length_cons,
        List.length_nil] at hc
      omega
  · intro he
    have hlen : c.2.length = 1 := by
      have hpos : c.2.length ≠ 0 := fun h => hcc.1 (List.eq_nil_of_length_eq_zero h)
      simp only [List.length_append, haa, hbb, List.length_cons, List.length_nil] at hc
      omega
    obtain ⟨cc,hcc'⟩ : ∃ m, c.2 = [m] := by
      cases he : c.2 with
      | nil => simp [he] at hlen
      | cons m w =>
        have hw : w = [] := List.eq_nil_of_length_eq_zero (by simpa [he] using hlen)
        exact ⟨m,by simp [hw]⟩
    have hh := (separated a.1).2.2 aa (ha aa (by simp [haa]))
      ab (ha ab (by simp [haa])) bb hba
      cc (by rw [← hac]; exact hc' cc (by simp [hcc']))
    apply hh
    simpa [goalView, haa, hbb, hcc'] using congrArg view he
  · have hpos : 0 < c.2.length := List.length_pos_iff.mpr hcc.1
    simp only [List.length_append, hbb, List.length_cons, List.length_nil] at hc
    omega

def oneMiddle (_ b _ : Segment) : Prop := b.2.length = 1

/-- A literal legal counterexample to universal charge-preserving
    containment by triples with exactly one middle move. -/
theorem not_covers_one_middle : ¬ coversRaw oneMiddle := by
  intro h
  let a : Segment := (false,[0])
  let b : Segment := (true,[3,4])
  let c : Segment := (false,[0])
  have hp : proper [a,b,c] := by
    simp [a,b,c,proper,board] <;> decide
  have hm : (a.2,b.2,c.2) ∈ Fto.Construct23.PricedTripleRoute.bank a.1 b.1 c.1 := by
    apply (bank_iff _ _ _ _ _ _).2
    have ha : onSide false 0 := (mem_alphabet false 0).1 (by decide +kernel)
    have hb : onSide true 3 := (mem_alphabet true 3).1 (by decide +kernel)
    have hc : onSide true 4 := (mem_alphabet true 4).1 (by decide +kernel)
    simpa [a,b,c] using (show onSide false 0 ∧ (onSide true 3 ∧ onSide true 4) ∧
      onSide false 0 ∧ (2:Nat) ≤ 2 ∧ 1+1 ≤ 5 from ⟨ha,⟨hb,hc⟩,ha,by decide,by decide⟩)
  obtain ⟨a',b',c',hp',hk,hcost,he⟩ :=
    h solved a b c ⟨[],rfl⟩ hp (by decide) (by decide) hm
  have hc' : (a'.2 ++ b'.2 ++ c'.2).length ≤ 4 := by
    change (a'.2 ++ b'.2 ++ c'.2).length ≤ 4 at hcost
    exact hcost
  have hn := no_one_turn_middle a' b' c' hp' hk hc'
  apply hn
  exact he.symm

/-- Any catalogue restricted to one middle turn fails the same local
    containment test, irrespective of its other filters. -/
theorem no_one_middle_catalogue {keep : Segment → Segment → Segment → Prop}
    (hkeep : ∀ a b c, keep a b c → b.2.length = 1) : ¬ coversRaw keep := by
  intro h
  apply not_covers_one_middle
  intro s a b c hs hp hb hac hm
  obtain ⟨a',b',c',hp',hk,hc,he⟩ := h s a b c hs hp hb hac hm
  exact ⟨a',b',c',hp',hkeep _ _ _ hk,hc,he⟩

#print axioms no_one_middle_catalogue
#print axioms not_covers_one_middle
#print axioms no_one_turn_middle
end Fto.Construct23.MiddleTwoObstruction
