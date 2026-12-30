import Fto.Lower.Orbit

/-! Mathematical layout of the worker's 36-byte row. Offsets apply to
both site and label numbers. This checks the native model and offset
arithmetic, not binary I/O or execution of the C++ implementation. -/
namespace Fto.Lower.Packed

abbrev Slot := Fin 36
abbrev Row := Slot → Nat

def site (i : Slot) : Site := ⟨i.val + 24,by omega⟩
def pack (s : State) : Row := fun i => s (site i) - 24
def Valid (s : State) := ∀ i, 24 ≤ s (site i) ∧ s (site i) < 60

theorem pack_range {s : State} (h : Valid s) (i : Slot) : pack s i < 36 := by
  have := h i
  unfold pack
  omega

theorem pack_body (s : State) : pack (body s) = pack s := by
  funext i
  have h : ¬ (site i).val < 24 := by simp [site]
  simp [pack,body,h]

theorem pack_eq {s t : State} (hs : Valid s) (ht : Valid t) :
    pack s = pack t ↔ body s = body t := by
  constructor
  · intro h
    funext j
    by_cases d : j.val < 24
    · simp [body,d]
    let i : Slot := ⟨j.val-24,by omega⟩
    have e : site i = j := by apply Fin.ext; simp [site,i]; omega
    have a := hs i
    have b := ht i
    have c := congrFun h i
    unfold pack at c
    rw [e] at a b c
    simp only [body, ite_eq_right d]
    omega
  · intro h
    rw [← pack_body s,h,pack_body]

def offset (m : Move) (i : Slot) : Slot := ⟨(src m (site i)).val - 24,by omega⟩
def advance (x : Row) (m : Move) : Row := fun i => x (offset m i)

set_option maxHeartbeats 4000000 in
theorem source : ∀ m i, site (offset m i) = src m (site i) := by decide +kernel

theorem pack_step (s : State) (m : Move) :
    pack (step s m) = advance (pack s) m := by
  funext i
  simp [pack,advance,source,step]

theorem pack_run (s : State) (w : List Move) :
    pack (run s w) = w.foldl advance (pack s) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change pack (run (step s m) w) = w.foldl advance (advance (pack s) m)
    rw [ih,pack_step]

theorem valid_run {s : State} (h : Valid s) (w : List Move) : Valid (run s w) := by
  induction w generalizing s with
  | nil => exact h
  | cons m w ih =>
    apply ih (s := step s m)
    intro i
    simpa only [source,step] using h (offset m i)

theorem valid_legal {s : State} (h : legal s) : Valid s := by
  obtain ⟨w,rfl⟩ := h
  exact valid_run (by unfold Valid; decide +kernel) w

theorem valid_frame : ∀ r, Valid (Orbit.frame r) := by unfold Valid; decide +kernel

theorem hit_iff {s : State} (h : legal s) (w : List Move) (r : Fin 12) :
    w.foldl advance (pack s) = pack (Orbit.frame r) ↔
      run (body s) w = body (Orbit.frame r) := by
  rw [← pack_run,← body_run]
  exact pack_eq (valid_run (valid_legal h) w) (valid_frame r)

def position (k : Orbit.Generator) (i : Slot) : Slot :=
  ⟨(Orbit.pos k (site i)).val - 24,by omega⟩

def image (k : Orbit.Generator) (x : Row) : Row :=
  fun i => Orbit.col k (x (position k i) + 24) - 24

private theorem pos_eq : ∀ k i, site (position k i) = Orbit.pos k (site i) := by decide +kernel

theorem pack_act {s : State} (h : Valid s) (k : Orbit.Generator) :
    pack (Orbit.act k s) = image k (pack s) := by
  funext i
  simp only [pack,image,Orbit.act,Nat.sub_add_cancel (h (position k i)).1]
  rw [pos_eq]

theorem valid_act {s : State} (h : Valid s) (k : Orbit.Generator) : Valid (Orbit.act k s) := by
  intro i
  have range : ∀ g (j : Slot), 24 ≤ Orbit.col g (site j).val ∧ Orbit.col g (site j).val < 60 :=
    by decide +kernel
  let j : Slot := ⟨pack s (position k i),pack_range h _⟩
  have eq : (site j).val = s (Orbit.pos k (site i)) := by
    change s (site (position k i)) - 24 + 24 = _
    rw [Nat.sub_add_cancel (h (position k i)).1]
    rw [pos_eq]
  unfold Orbit.act
  rw [← eq]
  exact range k j

end Fto.Lower.Packed
