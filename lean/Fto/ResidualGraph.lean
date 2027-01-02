import Fto.SingleSideCore

namespace Fto.Physical.ResidualGraph
open Projection SingleSide

/-- A join can include depth-ten classes skipped by the uniform test.
The two sides only have to meet when both land in the list. -/
structure Sound (ix : Join.Index) : Prop where
  small : ∀ r ∈ ix.reps, ∀ i, readSite r.raw i < 60
  pairs : ∀ r ∈ ix.reps, ∀ e, ix.test Fibre.allTables r e = true
  exchangeOK : ∀ r ∈ ix.reps, ∀ a : Symmetry.Index,
    24 ≤ Symmetry.act a (readSite r.raw) 45 → ix.second (Symmetry.act a (readSite r.raw))

def ListedBy (ix : Join.Index) (b : Side) (s : State) :=
  ∃ u, ix.first u ∧ Trace u b s

variable {ix : Join.Index} {g : Graph}

/-- The geometric join uses only the bases of the tiles. A shorter collection
of solution words can reuse the same projection index and corner argument. -/
theorem joinedRows (sound : Sound ix) {ts : List Fibre.Tile}
    (small : ∀ t ∈ ts, ∀ i, t.state i < 60)
    (pairs : ∀ r ∈ ix.reps, ∀ e, ix.test ts r e = true)
    {s} (hs : legal s) (listed : ∀ b, ListedBy ix b s) : Fibre.matchesRows ts s := by
  obtain ⟨u,hu,ha⟩ := listed false
  obtain ⟨t,ho,raw⟩ := RawOrbit.lift ha.info.1.symm hs
  have both : ∀ b, ListedBy ix b t := by
    clear raw
    induction ho with
    | start he => exact he.symm ▸ listed
    | change k _ ih =>
      intro b
      obtain ⟨v,hv,h⟩ := ih (exchange k b)
      have inv : ∀ g b, exchange g (exchange g b) = b := by decide +kernel
      exact ⟨v,hv,by simpa only [inv] using Trace.frame k h⟩
  obtain ⟨_,valid,_,back⟩ := OneSide.normalizeRows small (fun _ => False)
    hs (fun ⟨_,h⟩ => h) ho
  obtain ⟨e,he⟩ := OneSide.exactEdges raw.symm valid
  apply back
  apply Join.Index.correct pairs u hu e t raw.symm.1 he
  obtain ⟨_,⟨r,hr,rfl⟩,trace⟩ := both true
  obtain ⟨z,hz,hb⟩ := trace.info.2
  obtain ⟨a,rfl⟩ := (Symmetry.orbit_iff (sound.small r hr)).mp hz
  have large : 24 ≤ t 45 := by
    obtain ⟨f,w,rfl⟩ := toFrame ⟨s,hs,ho⟩
    rw [readPull]
    have big : ∀ (f : Fin 12) j, centre true j → 24 ≤ Orbit.frame f j := by decide +kernel
    exact big _ _ ((pullStable true w 45).2 (by decide))
  obtain ⟨v,hv,hc⟩ := sound.exchangeOK r hr a (by rw [hb.1 _ (by decide)]; exact large)
  refine ⟨v,?_,fun j hj => (hc j hj).trans (hb.1 j hj)⟩
  change v ∈ ix.find (Join.key t)
  rw [← Family.key_same hb]
  exact hv

theorem joined (sound : Sound ix) {s} (hs : legal s)
    (listed : ∀ b, ListedBy ix b s) : within s 32 :=
  Fibre.directAll hs (joinedRows sound Fibre.combinedRange sound.pairs hs listed)

/-- No reachesIn test is needed for a deferred projection. An actual
descent suffices for small ranks even if some ranks are overestimates. -/
theorem reduce32 (sound : Sound ix) (check : Checked g) (desc : Descent g)
    (base : ∀ j b s, legal s → canon (b,s) = target j → within s 23)
    (pending : List Slot)
    (incl : ∀ q ∈ pending, ListedBy ix false (g.rep q))
    (high : ∀ q, (g.rank q).val = 11 → q ∈ pending)
    (ten : ∀ q, (g.rank q).val = 10 → q ∉ pending → Fibre32 (g.rep q)) :
    upper 32 := by
  intro s hs
  apply Classical.byContradiction
  intro bad
  apply bad
  apply joined sound hs
  intro b
  obtain ⟨q,hq⟩ := traced check hs b
  have eq := sameClass.mpr hq.info.1.symm
  by_cases low : (g.rank q).val ≤ 9
  · obtain ⟨j,n,hn,path⟩ := shallow desc q low
    obtain ⟨w,hw,hit⟩ := realize path b s eq
    exact False.elim (bad (prepend (base j _ _ (legal_run hs w) hit) (by omega)))
  by_cases openSlot : q ∈ pending
  · obtain ⟨u,hu,trail⟩ := incl q openSlot
    exact ⟨u,hu,trail.chain hq⟩
  have ne : (g.rank q).val ≠ 11 := fun h => openSlot (high q h)
  exact False.elim (bad (deep hs eq (ten q (by omega) openSlot)))

end Fto.Physical.ResidualGraph
