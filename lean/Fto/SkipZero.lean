import Fto.Downhill

namespace Fto.Physical.ProductGraph
open Projection SingleSide

namespace SkipZero
set_option maxHeartbeats 8000000

private def rotate (k : Fin 4) (m : Move) : Move :=
  if k = 0 then m else Orbit.mv (Fin.ofNat 6 (k.val + 1)) m

private theorem rotateEq (k : Fin 4) (m : Move) :
    canon (false,step solved m) = canon (false,step solved (rotate k m)) := by
  unfold rotate
  split
  · rfl
  · rename_i hk
    let a := Fin.ofNat 6 (k.val + 1)
    have fixed : ∀ i : Fin 4, i ≠ 0 → ∀ j,
        Orbit.act (Fin.ofNat 6 (i.val + 1)) solved j = solved j := by decide +kernel
    have keep : ∀ i : Fin 4, exchange (Fin.ofNat 6 (i.val + 1)) false = false := by
      decide +kernel
    have h := Related.frame a false (step solved m)
    have act : Orbit.act a (step solved m) = step (Orbit.act a solved) (Orbit.mv a m) :=
      Orbit.equiv a solved [m]
    rw [act,show Orbit.act a solved = solved from funext (fixed k hk),
        show exchange a false = false from keep k] at h
    exact sameClass.mpr h

private theorem shifts (u : Algebra.Shift) :
    canon (false,step solved (Algebra.move u)) = target 0 := by
  let d := fun (v : Algebra.Shift) (f : Face) =>
    if v.val % 4 = f.val then (if v.val < 4 then (2 : Trit) else 1) else 0
  have hc : ∀ v j, centre false j → step solved (Algebra.move v) j = solved j := by
    decide +kernel
  have he : ∀ v j, edge j → ∀ f i,
      step solved (Algebra.move v) j = (piece false f i).val ↔
      solved j = (piece false f (i + d v f)).val := by
    unfold d
    decide +kernel
  exact sameClass.mpr (.raw ⟨hc u,d u,he u⟩)

theorem incoming {p} (edge : neighbor p (target 0)) :
    p = target 0 ∨ p = target 8 := by
  obtain ⟨x,m,rfl,h⟩ := edge
  have back : neighbor (canon (false,solved)) (canon x) := by
    refine ⟨advance x m,inverse m,h,?_⟩
    simp [advance,undo_step]
  obtain ⟨n,hn⟩ := liftClass back
  rw [← hn]
  have all : ∀ v : Move, (∃ u, v = Algebra.move u) ∨
      ∃ i j k, v = rotate i (rotate j (rotate k 7)) := by decide +kernel
  rcases all n with ⟨u,rfl⟩ | ⟨i,j,k,rfl⟩
  · exact .inl (shifts u)
  · exact .inr (((rotateEq k 7).trans (rotateEq j _)).trans (rotateEq i _)).symm

/-- A path entering zero from outside must first visit eight. -/
theorem truncate {p t n} (path : Path n p t) (ht : t = target 0) :
    p = target 0 ∨ ∃ k, k < n ∧ Path k p (target 8) := by
  induction path with
  | stop _ => exact .inl ht
  | more edge _ ih =>
    rcases ih ht with eq | ⟨k,hk,tail⟩
    · rw [eq] at edge
      rcases incoming edge with h | h
      · exact .inl h
      · exact .inr ⟨0,by omega,h ▸ Path.stop _⟩
    · exact .inr ⟨k+1,by omega,.more edge tail⟩

theorem reroute {j : Label} {p n} (path : Path n p (target j)) (hn : n ≤ 9) :
    ∃ i : Label, i ≠ 0 ∧ ∃ k, k ≤ 9 ∧ Path k p (target i) := by
  by_cases hj : j = 0
  · subst j
    refine ⟨8,by decide,?_⟩
    rcases truncate path rfl with rfl | ⟨k,hk,tail⟩
    · exact ⟨1,by decide,.more ⟨(false,solved),7,rfl,rfl⟩ (.stop _)⟩
    · exact ⟨k,by omega,tail⟩
  · exact ⟨j,hj,n,hn,path⟩

end SkipZero

/-- Keep the original rank table and all 27 descent seeds. Only the
26 nonzero target classes require a uniform 23-turn finish. -/
theorem skipZero32 (d : Slot → Fin 11) (next : Downhill d)
    (base : ∀ j, j ≠ 0 → ∀ b s, legal s → canon (b,s) = target j → within s 23)
    (ten : ∀ q, (budget d q).val = 10 → q ∉ rareSlots →
      Fibre32 ((concrete d).rep q)) : upper 32 := by
  intro s hs
  apply Classical.byContradiction
  intro bad
  apply bad
  apply ResidualGraph.joined rareSound hs
  intro b
  obtain ⟨q,hq⟩ := traced (complete d) hs b
  have eq := sameClass.mpr hq.info.1.symm
  by_cases low : (budget d q).val ≤ 9
  · obtain ⟨j,n,hn,path⟩ := shallow (descend next) q low
    obtain ⟨i,hi,k,hk,route⟩ := SkipZero.reroute path (Nat.le_trans hn low)
    obtain ⟨w,hw,hit⟩ := realize route b s eq
    exact False.elim (bad (prepend (base i hi _ _ (legal_run hs w) hit) (by omega)))
  by_cases pending : q ∈ rareSlots
  · obtain ⟨u,hu,trail⟩ := rareListed (budget d) rareAgreement q pending
    exact ⟨u,hu,trail.chain hq⟩
  have ne : (budget d q).val ≠ 11 := by
    intro h
    apply pending
    rcases lastRank h with rfl | rfl | rfl <;> decide +kernel
  exact False.elim (bad (deep hs eq (ten q (by omega) pending)))

end Fto.Physical.ProductGraph
