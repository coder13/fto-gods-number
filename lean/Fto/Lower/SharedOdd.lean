import Fto.Lower.SharedShell

/-! The last odd length after two streamed layers. At d=9 it suffices
to test translated middle edges between second successors of shell 9.
We use the shorter *graph* exclusion from noWalkTwo. A puzzle-only
exclusion need not rule out shorter paths in a coarser graph. -/
namespace Fto.Lower.SharedShell

variable {Q : Type} {E : Q → Q → Prop} {T : Q → Q} {q : Q} {d i j : Nat}

/-- A crossing on any shell gives a graph walk, even if the quotient
introduces shortcuts that do not lift to actual puzzle solutions. -/
theorem Hit.walk {rank : Q → Nat} (M : Mirror E T)
    (h : Hit E T rank (Shell E q i) j) : Walk E (T q) (i+(j+i)) q := by
  obtain ⟨x,y,hx,hy,_,w⟩ := h
  exact (hx.1.mirror M).join (w.join (hy.1.rev M))

/-- For streamed work it is enough to cover the final exact shell.
A superset may contain duplicates or states at smaller distances. -/
theorem secondCover {x : Q} (h : Shell E q (d+2) x) :
    Next E (Next E (Shell E q d)) x := by
  obtain ⟨y,p,e⟩ := successor h
  exact ⟨y,successor p,e⟩

/-- No translated crossing can occur on the last shell if the oriented
probes on its cover all miss. Both orientations of equal ranks remain
eligible. The rank can be the edge bucket alone. -/
theorem oddPass (M : Mirror E T) (rank : Q → Nat)
    (short : ∀ k, k ≤ 2*d+4 → ¬ Walk E (T q) k q)
    (S : Q → Prop) (cover : ∀ x, Shell E q (d+2) x → S x)
    (miss : ∀ x y, S x → S y → rank x ≤ rank y → ¬ E (T x) y) :
    ∀ i, i ≤ d+2 → ∀ j, j ≤ 1 → ¬ Hit E T rank (Shell E q i) j := by
  intro i hi j hj h
  by_cases small : i+(j+i) ≤ 2*d+4
  · exact short _ small (h.walk M)
  · have ei : i = d+2 := by omega
    have ej : j = 1 := by omega
    subst i j
    obtain ⟨x,y,hx,hy,r,e⟩ := Hit.one.mp h
    exact miss x y (cover x hx) (cover y hy) r e

/-- A streaming implementation can hash the right bucket with a
one-sided filter. Each left row x emits destination keys by moving
and then translating. The left source rank is that of x, before the
middle move. Neither filter injectivity nor unique outputs are needed. -/
theorem streamedMiss {A : Type} (M : Mirror E T) (rank : Q → Nat)
    (S : Q → Prop) (code : Q → A) (present : Nat → A → Prop)
    (inserted : ∀ y, S y → present (rank y) (code y))
    (probe : ∀ x z, S x → E x z → rank x ≤ rank (T z) →
      ¬ present (rank (T z)) (code (T z))) :
    ¬ Hit E T rank S 1 := by
  intro h
  obtain ⟨x,y,hx,hy,r,e⟩ := Hit.one.mp h
  have step : E x (T y) := by simpa only [M.twice] using M.map e
  have miss := probe x (T y) hx step
  rw [M.twice] at miss
  exact miss r (inserted y hy)

/-- The quotient can be streamed or materialized. The final rank may
differ from the one used by earlier passes. -/
theorem excludeOdd (M : Mirror E T) (rank : Q → Nat)
    (short : ∀ k, k ≤ 2*d+4 → ¬ Walk E (T q) k q)
    (S : Q → Prop) (cover : ∀ x, Shell E q (d+2) x → S x)
    (miss : ∀ x y, S x → S y → rank x ≤ rank y → ¬ E (T x) y)
    (key : State → Q) (t : State) (start : key t = T q)
    (finish : ∀ s, goal s → key s = q)
    (turn : ∀ w m, E (key (run t w)) (key (step (run t w) m))) :
    ¬ within t (2*d+5) :=
  exclude M rank (by omega : 2*d+5 ≤ 2*(d+2)+2)
    (oddPass M rank short S cover miss) (by intro h; omega)
    key t start finish turn

/-- At depth nine the ordinary shell probes cover 0–19 and the
translated union comparison covers 20–22. Length 23 only needs the
second successors on both sides of a single translated turn. -/
theorem exclude23 (M : Mirror E T) (rank : Q → Nat)
    (pass : ∀ i, i ≤ 9 → ∀ j, j ≤ 1 → ¬ Hit E T rank (Shell E q i) j)
    (extra : ¬ Hit E T rank (TwoNext E (Shell E q 9)) 0)
    (miss : ¬ Hit E T rank (Next E (Next E (Shell E q 9))) 1)
    (key : State → Q) (t : State) (start : key t = T q)
    (finish : ∀ s, goal s → key s = q)
    (turn : ∀ w m, E (key (run t w)) (key (step (run t w) m))) :
    ¬ within t 23 :=
  excludeOdd (d := 9) M rank (fun _ h => noWalkTwo M rank h pass extra)
    (Next E (Next E (Shell E q 9))) (fun _ => secondCover)
    (fun x y a b r e => miss (Hit.one.mpr ⟨x,y,a,b,r,e⟩))
    key t start finish turn

end Fto.Lower.SharedShell
