import Fto.Entrance.Row49

namespace Fto.Physical.Family
set_option maxRecDepth 8192

private theorem checks : ∀ r ∈ Join.J11.index.reps, checkEntranceRow Join.J11.index r := by
  change ∀ r ∈ Join.J11.rows, checkEntranceRow Join.J11.index r
  simp only [Join.J11.rows, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true]
  exact ⟨entranceRow0, entranceRow1, entranceRow2, entranceRow3, entranceRow4,
    entranceRow5, entranceRow6, entranceRow7, entranceRow8, entranceRow9,
    entranceRow10, entranceRow11, entranceRow12, entranceRow13, entranceRow14,
    entranceRow15, entranceRow16, entranceRow17, entranceRow18, entranceRow19,
    entranceRow20, entranceRow21, entranceRow22, entranceRow23, entranceRow24,
    entranceRow25, entranceRow26, entranceRow27, entranceRow28, entranceRow29,
    entranceRow30, entranceRow31, entranceRow32, entranceRow33, entranceRow34,
    entranceRow35, entranceRow36, entranceRow37, entranceRow38, entranceRow39,
    entranceRow40, entranceRow41, entranceRow42, entranceRow43, entranceRow44,
    entranceRow45, entranceRow46, entranceRow47, entranceRow48, entranceRow49, trivial⟩

/-- Check the exchanged representatives against the B index. The padded
centre at 45 has a corner colour in frames preserving checkerboards.
There are 50 representatives and 12 × 48 frames for each. -/
theorem second_of_act (r : Join.Row) (hr : r ∈ Join.J11.index.reps) (g : Symmetry.Index)
    (h : 24 ≤ Symmetry.act g (readSite r.raw) 45) :
    Join.J11.index.second (Symmetry.act g (readSite r.raw)) := by
  obtain ⟨v,hv,hc⟩ := List.any_eq_true.mp (checks r hr g.1 g.2 h)
  exact ⟨v,hv,fun i hi => of_decide_eq_true hc i hi⟩

end Fto.Physical.Family
