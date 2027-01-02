import Fto.Orbit

/-! A kernel-checkable finite cover for an upper bound, with optional
symmetry links. Every node supplies a solution and a link for each move.
The checker is intended for small covers or independently generated chunks.
A complete cover of the full puzzle is not included here. -/
namespace Fto.DiameterCertificate

/-- An exact diameter includes both a universal upper bound and a legal
position which cannot be solved in fewer moves. -/
def Exact (n : Nat) : Prop :=
  upper n ∧ ∀ k, k < n → ¬ upper k

theorem upper_mono {a b : Nat} (h : a ≤ b) (u : upper a) : upper b :=
  fun s hs => weaken (u s hs) h

theorem exact_of_witness {n : Nat} (u : upper n) {s : State}
    (hs : legal s) (h : ∀ k, k < n → ¬ within s k) : Exact n :=
  ⟨u, fun k hk uk => h k hk (uk s hs)⟩

theorem exact_of_predecessor {n : Nat} (u : upper (n+1))
    (lo : ¬ upper n) : Exact (n+1) := by
  refine ⟨u, fun k hk uk => lo (upper_mono ?_ uk)⟩
  omega

private theorem and_true {a b : Bool} (h : (a && b) = true) :
    a = true ∧ b = true := by simpa only [Bool.and_eq_true] using h

def same (s t : State) : Bool :=
  (List.finRange 60).all fun i => s i == t i

theorem same_sound {s t : State} (h : same s t = true) : s = t := by
  funext i
  have hi := List.all_eq_true.mp h i (List.mem_finRange i)
  exact beq_iff_eq.mp hi

/-- Apply a recorded sequence of the six proved symmetry generators. -/
def transform (s : State) (gs : List Orbit.Generator) : State :=
  gs.foldl (fun t g => Orbit.act g t) s

theorem transform_from {P : State → Prop} {s : State}
    (h : Orbit.From P s) (gs : List Orbit.Generator) :
    Orbit.From P (transform s gs) := by
  induction gs generalizing s with
  | nil => exact h
  | cons g gs ih => exact ih (Orbit.From.change g h)

structure Link where
  index : Nat
  generators : List Orbit.Generator

structure Node where
  start : Nat
  word : List Move
  frame : Fin 12
  links : List Link

def state (c : Node) : State := readSite c.start

def solutionOK (n : Nat) (c : Node) : Bool :=
  decide (c.word.length ≤ n) && same (run (state c) c.word) (Orbit.frame c.frame)

theorem solution_sound {n : Nat} {c : Node} (h : solutionOK n c = true) :
    within (state c) n := by
  obtain ⟨hl,he⟩ := and_true h
  exact ⟨c.word, of_decide_eq_true hl, c.frame, same_sound he⟩

def linkOK (cs : List Node) (s : State) (l : Link) : Bool :=
  match cs[l.index]? with
  | none => false
  | some c => same (transform (state c) l.generators) s

def Represented (cs : List Node) : State → Prop :=
  Orbit.From (fun s => ∃ c ∈ cs, state c = s)

theorem link_sound {cs : List Node} {s : State} {l : Link}
    (h : linkOK cs s l = true) : Represented cs s := by
  unfold linkOK at h
  cases e : cs[l.index]? with
  | none => simp [e] at h
  | some c =>
    simp only [e] at h
    have hc : c ∈ cs := List.mem_of_getElem? e
    have he := same_sound h
    rw [← he]
    exact transform_from (Orbit.From.start ⟨c,hc,rfl⟩) _

def nodeOK (n : Nat) (cs : List Node) (c : Node) : Bool :=
  solutionOK n c && (List.finRange 16).all fun m =>
    match c.links[m.val]? with
    | none => false
    | some l => linkOK cs (step (state c) m) l

def check (n : Nat) (cs : List Node) (root : Link) : Bool :=
  linkOK cs solved root && cs.all (nodeOK n cs)

theorem mv_surjective (g : Orbit.Generator) (m : Move) :
    ∃ m', Orbit.mv g m' = m := by
  have h : ∀ g : Orbit.Generator, ∀ m : Move, ∃ m', Orbit.mv g m' = m := by
    decide +kernel
  exact h g m

theorem act_step (g : Orbit.Generator) (s : State) (m : Move) :
    Orbit.act g (step s m) = step (Orbit.act g s) (Orbit.mv g m) := by
  exact Orbit.equiv g s [m]

theorem represented_step {n : Nat} {cs : List Node}
    (ok : cs.all (nodeOK n cs) = true) {s : State}
    (hs : Represented cs s) (m : Move) : Represented cs (step s m) := by
  induction hs generalizing m with
  | start h =>
    obtain ⟨c,hc,rfl⟩ := h
    have hn := List.all_eq_true.mp ok c hc
    obtain ⟨_,hl⟩ := and_true hn
    have hm := List.all_eq_true.mp hl m (List.mem_finRange m)
    cases e : c.links[m.val]? with
    | none => simp [e] at hm
    | some l =>
      apply link_sound (l := l)
      simpa [e] using hm
  | change g _ ih =>
    obtain ⟨m',he⟩ := mv_surjective g m
    rw [← he, ← act_step]
    exact Orbit.From.change g (ih m')

theorem represented_within {n : Nat} {cs : List Node}
    (ok : cs.all (nodeOK n cs) = true) {s : State}
    (hs : Represented cs s) : within s n := by
  apply Orbit.expand _ s hs
  rintro t ⟨c,hc,rfl⟩
  have hn := List.all_eq_true.mp ok c hc
  exact solution_sound (and_true hn).1

theorem represented_run {n : Nat} {cs : List Node}
    (ok : cs.all (nodeOK n cs) = true) (w : List Move) {s : State}
    (hs : Represented cs s) : Represented cs (run s w) := by
  induction w generalizing s with
  | nil => exact hs
  | cons m w ih => exact ih (represented_step ok hs m)

/-- The finite checker covers all legal states by induction on their
construction from solved. The certificate need not contain every image. -/
theorem upper_sound {n : Nat} {cs : List Node} {root : Link}
    (h : check n cs root = true) : upper n := by
  obtain ⟨hr,hc⟩ := and_true h
  intro s hs
  obtain ⟨w,rfl⟩ := hs
  exact represented_within hc (represented_run hc w (link_sound hr))

theorem exact_sound {n : Nat} {cs : List Node} {root : Link}
    (h : check (n+1) cs root = true) (lo : ¬ upper n) : Exact (n+1) :=
  exact_of_predecessor (upper_sound h) lo

/-- Site permutation for a word, used by generated concrete certificates. -/
def pull : List Move → Site → Site
  | [] => id
  | m :: w => src m ∘ pull w

theorem run_site (s : State) (w : List Move) (i : Site) :
    run s w i = s (pull w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact ih (step s m)

theorem legal_by_path (s : State) (w : List Move)
    (h : ∀ i, solved (pull w i) = s i) : legal s := by
  refine ⟨w, funext ?_⟩
  intro i
  exact (run_site solved w i).trans (h i)

theorem within_by_word (s : State) (w : List Move) (r : Fin 12) (n : Nat)
    (len : w.length ≤ n) (h : ∀ i, s (pull w i) = Orbit.frame r i) : within s n := by
  refine ⟨w, len, r, funext ?_⟩
  intro i
  exact (run_site s w i).trans (h i)

-- A real move certificate exercises the solution checker. It does not
-- satisfy the global closure check and is not a diameter claim.
def pack (s : State) : Nat :=
  (List.finRange 60).foldr (fun i acc => s i + 256 * acc) 0

def smoke : Node := ⟨pack (step solved 0), [8], 0, []⟩

theorem smoke_checked : solutionOK 1 smoke = true := by decide +kernel

theorem smoke_within : within (state smoke) 1 := solution_sound smoke_checked

#print axioms upper_sound
#print axioms exact_sound
#print axioms smoke_within
end Fto.DiameterCertificate
