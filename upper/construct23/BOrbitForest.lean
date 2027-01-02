import BOrbitKey

/-! Charged families of full B orbits based at variable legal anchors.
    Distinct anchors need not denote distinct orbits. -/
namespace Fto.Construct23.BOrbitForest
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.BOrbitKey Fto.Construct23.FullBPhysical
open Fto.Construct23.ArrivalUnion

set_option maxRecDepth 100000
set_option maxHeartbeats 0
noncomputable section
open scoped Classical

def Reaches (s t : State) : Prop :=
  ∃ w : List Move, (∀ m ∈ w, onB m) ∧ run s w = t

private theorem bounded_run' (w : List Move) (s : State) (hs : bounded s) :
    bounded (run s w) := by
  induction w generalizing s with
  | nil => exact hs
  | cons m w ih => exact ih (step s m) (fun i => hs (src m i))

private theorem bounded_legal {s : State} (hs : legal s) : bounded s := by
  obtain ⟨w,rfl⟩ := hs
  exact bounded_run' w solved (by unfold bounded; decide +kernel)

private theorem inverse_B : ∀ m, onB m → onB (inverse m) := by decide +kernel

private theorem back_B (w : List Move) (hw : ∀ m ∈ w, onB m) :
    ∀ m ∈ back w, onB m := by
  induction w with
  | nil => simp [ArrivalUnion.back]
  | cons m w ih =>
    intro j hj
    rcases List.mem_append.mp hj with hj | hj
    · exact ih (fun k hk => hw k (by simp [hk])) j hj
    · have : j = inverse m := List.mem_singleton.mp hj
      subst j
      exact inverse_B _ (hw m (by simp))

theorem reaches_symm {s t : State} (h : Reaches s t) : Reaches t s := by
  obtain ⟨w,hw,he⟩ := h
  refine ⟨back w, ?_, ?_⟩
  · exact back_B w hw
  · rw [← he, ArrivalUnion.undo]

theorem reaches_trans {s t u : State} (h : Reaches s t) (g : Reaches t u) :
    Reaches s u := by
  obtain ⟨w,hw,he⟩ := h
  obtain ⟨v,hv,hf⟩ := g
  exact ⟨w ++ v, fun m hm => (List.mem_append.mp hm).elim (hw m) (hv m),
    by rw [run_append, he, hf]⟩

/-- A full physical orbit at a variable anchor, with 11 turns charged. -/
def atKey (s : State) (z : Shell.Index × Edge) : State :=
  run s ((wordAt z.1 z.2).map bmove)

theorem atKey_injective {s : State} (hs : legal s) :
    Function.Injective (atKey s) := by
  rintro ⟨c,e⟩ ⟨d,f⟩ h
  obtain ⟨hc,he⟩ := (b_legal_key hs).mp h
  have hcd : c = d := by
    apply Fto.Construct23.FingerprintOrdering.key_injective
    change Fto.Construct23.FingerprintFinite.key (Shell.perm c) =
      Fto.Construct23.FingerprintFinite.key (Shell.perm d)
    rw [← (wordAt_spec c e).2.1, ← (wordAt_spec d f).2.1, hc]
  have hef : e = f := by
    rw [← (wordAt_spec c e).2.2, ← (wordAt_spec d f).2.2, he]
  exact Prod.ext hcd hef

theorem atKey_reaches (s : State) (z : Shell.Index × Edge) :
    Reaches s (atKey s z) := by
  refine ⟨_, ?_, rfl⟩
  intro m hm
  obtain ⟨k,_,rfl⟩ := List.mem_map.mp hm
  exact bmove_onB k

theorem reaches_atKey {s t : State} (hs : legal s) :
    Reaches s t ↔ ∃ z, atKey s z = t := by
  constructor
  · rintro ⟨w,hw,he⟩
    obtain ⟨u,hu⟩ := lift_word w hw
    obtain ⟨c,hc⟩ := Shell.represented HA.valid u
    refine ⟨(c,eWord u), ?_⟩
    unfold atKey
    rw [← he, ← hu]
    apply same_run ((wordAt_spec _ _).2.1.trans hc) (wordAt_spec _ _).2.2
    exact bounded_legal hs
  · rintro ⟨z,rfl⟩
    exact atKey_reaches _ _

def inventory (s : State) : List State :=
  (List.finRange 933120).map (fun i => atKey s (index i))

theorem index_surj : Function.Surjective index := by
  rintro ⟨c,e⟩
  refine ⟨⟨c.val * 81 + e.val, by have := c.isLt; have := e.isLt; omega⟩, ?_⟩
  apply Prod.ext <;> apply Fin.ext
  · change ((c.val * 81 + e.val) / 81) % 11520 = c.val
    have := c.isLt
    have := e.isLt
    omega
  · change ((c.val * 81 + e.val) % 81) % 81 = e.val
    have := e.isLt
    omega

theorem inventory_mem {s : State} (hs : legal s) (t : State) :
    t ∈ inventory s ↔ Reaches s t := by
  constructor
  · intro h
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp h
    exact atKey_reaches _ _
  · intro h
    obtain ⟨z,hz⟩ := (reaches_atKey hs).mp h
    obtain ⟨i,hi⟩ := index_surj z
    exact List.mem_map.mpr ⟨i,List.mem_finRange _,by rw [hi,hz]⟩

theorem inventory_nodup {s : State} (hs : legal s) : (inventory s).Nodup := by
  apply List.pairwise_map.mpr
  exact (List.nodup_finRange _).imp
    (fun h e => h (index_injective (atKey_injective hs e)))

theorem inventory_length (s : State) : (inventory s).length = 933120 := by
  simp [inventory]

/-- Reversible B transport costs at most 11 turns on a legal anchor. -/
theorem bound {s t : State} (hs : legal s) (ht : Reaches s t)
    {d : Nat} (hd : within s d) : within t (11 + d) := by
  have ht' : legal t := by
    obtain ⟨w,_,rfl⟩ := ht
    exact legal_run hs w
  obtain ⟨u,hu,he⟩ := reaches_symm ht
  obtain ⟨w,hw,hc,he'⟩ := eleven_native u hu
  have hws : run t w = s := (he' t (bounded_legal ht')).trans he
  exact prepend (hws ▸ hd) (by omega)

/-- The union of complete physical orbits, with a separate anchor cost.
    Different anchors must be proved to lie in different B orbits. -/
def forest (anchors : List State) : List State := anchors.flatMap inventory

theorem forest_spec (xs : List State) (legal_xs : ∀ s ∈ xs, legal s)
    (apart : ∀ s ∈ xs, ∀ t ∈ xs, s ≠ t → ¬ Reaches s t)
    (nd : xs.Nodup) (cost : ∀ s ∈ xs, within s 12) :
    (forest xs).Nodup ∧ (forest xs).length = xs.length * 933120 ∧
      ∀ t ∈ forest xs, legal t ∧ within t 23 := by
  classical
  have hn : (forest xs).Nodup := by
    apply ArrivalUnion.FiniteImages.flat_nodup xs inventory
    · intro s hs
      exact inventory_nodup (legal_xs s hs)
    · intro s hs t ht hne a ha b hb eq
      subst b
      exact apart s hs t ht hne (reaches_trans
        ((inventory_mem (legal_xs s hs) _).mp ha)
        (reaches_symm ((inventory_mem (legal_xs t ht) _).mp hb)))
    · exact nd
  refine ⟨hn, ?_, ?_⟩
  · unfold forest
    rw [List.length_flatMap]
    simp only [inventory_length]
    clear hn legal_xs apart nd cost
    induction xs with
    | nil => rfl
    | cons a xs ih =>
      simp only [List.map_cons, List.sum_cons, List.length_cons, Nat.succ_mul]
      rw [ih]
      omega
  · intro t ht
    obtain ⟨s,hs,ht⟩ := List.mem_flatMap.mp ht
    have hr := (inventory_mem (legal_xs s hs) _).mp ht
    obtain ⟨w,_,he⟩ := hr
    exact ⟨he ▸ legal_run (legal_xs s hs) w,
      weaken (bound (legal_xs s hs) ⟨w, by assumption, he⟩ (cost s hs)) (by decide)⟩

/-- The B moves preserve each solved B-ring reading, even though they
    rotate the sites within the ring. -/
private theorem ring_solved : ∀ (f : Fin 4) (i j : Fin 3),
    solved (WeakSliceCore.bRing f i) = solved (WeakSliceCore.bRing f j) := by
  decide +kernel

theorem solved_ring_invariant {t : State} (h : Reaches solved t)
    (f : Fin 4) (i : Fin 3) : t (WeakSliceCore.bRing f i) =
      solved (WeakSliceCore.bRing f i) := by
  obtain ⟨w,hw,rfl⟩ := h
  obtain ⟨u,hu⟩ := lift_word w hw
  rw [← hu, WeakSliceCore.rings]
  exact ring_solved _ _ _

/-- Move 0 changes a B-ring colour and therefore leaves the solved B orbit. -/
theorem separated : ¬ Reaches solved (step solved 0) := by
  intro h
  have eq := solved_ring_invariant h 1 0
  have ne : step solved 0 (WeakSliceCore.bRing 1 0) ≠
      solved (WeakSliceCore.bRing 1 0) := by decide +kernel
  exact ne eq

theorem two_anchors :
    (forest [solved, step solved 0]).Nodup ∧
      (forest [solved, step solved 0]).length = 1866240 ∧
      ∀ t ∈ forest [solved, step solved 0], legal t ∧ within t 12 := by
  classical
  have hs : legal solved := ⟨[],rfl⟩
  have ht : legal (step solved 0) := legal_run hs [0]
  have ne : solved ≠ step solved 0 := by
    intro eq
    exact separated ⟨[],by simp,eq⟩
  have apart : ∀ s ∈ [solved, step solved 0], ∀ t ∈ [solved, step solved 0],
      s ≠ t → ¬ Reaches s t := by
    intro s hs' t ht' hne hr
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hs' ht'
    rcases hs' with rfl | rfl <;> rcases ht' with rfl | rfl
    · exact hne rfl
    · exact separated hr
    · exact separated (reaches_symm hr)
    · exact hne rfl
  have hl : ∀ s ∈ [solved, step solved 0], legal s := by
    intro s hs'
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hs'
    rcases hs' with rfl | rfl
    · exact hs
    · exact ht
  have hn : ([solved, step solved 0] : List State).Nodup := by
    simp [ne]
  have hc : ∀ s ∈ [solved, step solved 0], within s 1 := by
    intro s hs'
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hs'
    rcases hs' with rfl | rfl
    · exact ⟨[],by decide,solved_goal⟩
    · exact ⟨[inverse 0],by decide,by
        change goal (step (step solved 0) (inverse 0))
        rw [undo_step]
        exact solved_goal⟩
  have hn' : (forest [solved, step solved 0]).Nodup := by
    apply ArrivalUnion.FiniteImages.flat_nodup _ inventory
    · intro s hs'; exact inventory_nodup (hl s hs')
    · intro s hs' t ht' hne a ha b hb eq
      subst b
      exact apart s hs' t ht' hne (reaches_trans
        ((inventory_mem (hl s hs') _).mp ha)
        (reaches_symm ((inventory_mem (hl t ht') _).mp hb)))
    · exact hn
  refine ⟨hn',by simp [forest, inventory_length],?_⟩
  intro t ht'
  obtain ⟨s,hs',ht'⟩ := List.mem_flatMap.mp ht'
  have hr := (inventory_mem (hl s hs') _).mp ht'
  obtain ⟨w,hw,he⟩ := hr
  exact ⟨he ▸ legal_run (hl s hs') w,
    weaken (bound (hl s hs') ⟨w,hw,he⟩ (hc s hs')) (by decide)⟩

/-- The sum of the three physical readings on each B ring is invariant
    under B moves. It separates many different short-word anchors. -/
def score (s : State) : List Nat :=
  (List.finRange 4).map fun f =>
    s (WeakSliceCore.bRing f 0) + s (WeakSliceCore.bRing f 1) +
      s (WeakSliceCore.bRing f 2)

private theorem sum_shift (g : Fin 3 → Nat) (d : Fin 3) :
    g (0 + d) + g (1 + d) + g (2 + d) = g 0 + g 1 + g 2 := by
  have hd : d = 0 ∨ d = 1 ∨ d = 2 := by
    have := d.isLt
    rcases d with ⟨d,hd⟩
    omega
  rcases hd with rfl | rfl | rfl <;> simp <;> omega

theorem score_reaches {s t : State} (h : Reaches s t) : score s = score t := by
  obtain ⟨w,hw,rfl⟩ := h
  obtain ⟨u,hu⟩ := lift_word w hw
  rw [← hu]
  unfold score
  apply List.map_congr_left
  intro f hf
  rw [WeakSliceCore.rings, WeakSliceCore.rings, WeakSliceCore.rings]
  exact (sum_shift (fun i => s (WeakSliceCore.bRing f i)) (eWord u |> fun e => offset e f)).symm

/-- Keep one actual prefix for each distinct ring-sum signature. -/
def select : List (List Move) → List (List Move)
  | [] => []
  | w :: ws =>
    let rest := select ws
    if score (run solved w) ∈ rest.map (fun u => score (run solved u))
      then rest else w :: rest

theorem select_subset (ws : List (List Move)) :
    ∀ w ∈ select ws, w ∈ ws := by
  induction ws with
  | nil => simp [select]
  | cons w ws ih =>
    intro v hv
    simp only [select] at hv
    split at hv
    · exact List.mem_cons_of_mem _ (ih _ hv)
    · rcases List.mem_cons.mp hv with h | h
      · exact List.mem_cons.mpr (Or.inl h)
      · exact List.mem_cons_of_mem _ (ih _ h)

theorem select_nodup (ws : List (List Move)) :
    ((select ws).map (fun w => score (run solved w))).Nodup := by
  induction ws with
  | nil => simp [select]
  | cons w ws ih =>
    simp only [select]
    split
    · exact ih
    · rename_i h
      exact List.nodup_cons.mpr ⟨h,ih⟩

def shortWords : Nat → List (List Move)
  | 0 => [[]]
  | n+1 => [] :: ((List.finRange 16).filter fun m => !decide (onB m)).flatMap
      (fun m => (shortWords n).map (m :: ·))

theorem shortWords_length (n : Nat) (w : List Move) (hw : w ∈ shortWords n) :
    w.length ≤ n := by
  induction n generalizing w with
  | zero => simpa [shortWords] using hw
  | succ n ih =>
    simp only [shortWords, List.mem_cons, List.mem_flatMap, List.mem_map] at hw
    rcases hw with rfl | ⟨m,_,v,hv,rfl⟩
    · simp
    · simp only [List.length_cons]
      have := ih _ hv
      omega

def selectedAnchors (n : Nat) : List State :=
  (select (shortWords n)).map (run solved)

private theorem nodup_of_map' {α β : Type} (f : α → β) (xs : List α)
    (h : (xs.map f).Nodup) : xs.Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨hx,ht⟩ := List.nodup_cons.mp h
    exact List.nodup_cons.mpr ⟨fun hm => hx (List.mem_map.mpr ⟨x,hm,rfl⟩),ih ht⟩

private theorem key_word_inj {κ : Type} (key : State → κ) (xs : List (List Move))
    (hd : (xs.map (fun w => key (run solved w))).Nodup)
    (u : List Move) (hu : u ∈ xs) (v : List Move) (hv : v ∈ xs)
    (he : key (run solved u) = key (run solved v)) : u = v := by
  induction xs with
  | nil => simp at hu
  | cons a xs ih =>
    obtain ⟨ha,ht⟩ := List.nodup_cons.mp hd
    rcases List.mem_cons.mp hu with hu | hu
    · subst u
      rcases List.mem_cons.mp hv with hv | hv
      · exact hv.symm
      · exact (ha (List.mem_map.mpr ⟨v,hv,he.symm⟩)).elim
    · rcases List.mem_cons.mp hv with hv | hv
      · subst v
        exact (ha (List.mem_map.mpr ⟨u,hu,he⟩)).elim
      · exact ih ht hu hv

/-- Any list of physical prefixes with different ring sums supplies
    disjoint complete B orbits. Prefixes may interleave both sides. -/
theorem invariant_prefix_spec {κ : Type} (key : State → κ)
    (inv : ∀ {s t}, Reaches s t → key s = key t)
    (ws : List (List Move)) (n : Nat)
    (hlen : ∀ w ∈ ws, w.length ≤ n)
    (hd : (ws.map (fun w => key (run solved w))).Nodup) :
    (forest (ws.map (run solved))).Nodup ∧
      (forest (ws.map (run solved))).length = ws.length * 933120 ∧
      ∀ t ∈ forest (ws.map (run solved)), legal t ∧ within t (11 + n) := by
  have hs : ∀ s ∈ ws.map (run solved), legal s := by
    intro s h
    obtain ⟨w,_,rfl⟩ := List.mem_map.mp h
    exact ⟨w,rfl⟩
  have ha : ∀ s ∈ ws.map (run solved), ∀ t ∈ ws.map (run solved),
      s ≠ t → ¬ Reaches s t := by
    intro s hs' t ht ne hr
    obtain ⟨u,hu,rfl⟩ := List.mem_map.mp hs'
    obtain ⟨v,hv,rfl⟩ := List.mem_map.mp ht
    have he := inv hr
    have eq := key_word_inj key ws hd u hu v hv he
    exact ne (congrArg (run solved) eq)
  have hn : (ws.map (run solved)).Nodup := by
    apply nodup_of_map' key
    simpa only [List.map_map, Function.comp_def] using hd
  have hc : ∀ s ∈ ws.map (run solved), within s n := by
    intro s h
    obtain ⟨w,hw,rfl⟩ := List.mem_map.mp h
    refine ⟨ArrivalUnion.back w, ?_, ?_⟩
    · rw [back_length]
      exact hlen w hw
    · rw [ArrivalUnion.undo]
      exact solved_goal
  have hnd : (forest (ws.map (run solved))).Nodup := by
    apply ArrivalUnion.FiniteImages.flat_nodup _ inventory
    · intro s h; exact inventory_nodup (hs s h)
    · intro s h t ht ne a ha' b hb eq
      subst b
      exact ha s h t ht ne (reaches_trans ((inventory_mem (hs s h) _).mp ha')
        (reaches_symm ((inventory_mem (hs t ht) _).mp hb)))
    · exact hn
  refine ⟨hnd, ?_, ?_⟩
  · unfold forest
    rw [List.length_flatMap]
    simp only [inventory_length]
    have hlen : ∀ xs : List State,
        (xs.map (fun _ => 933120)).sum = xs.length * 933120 := by
      intro xs
      induction xs with
      | nil => rfl
      | cons a xs ih =>
        simp only [List.map_cons, List.sum_cons, List.length_cons, Nat.succ_mul]
        rw [ih]
        omega
    rw [hlen, List.length_map]
  · intro t ht
    obtain ⟨s,hs',ht⟩ := List.mem_flatMap.mp ht
    obtain ⟨w,hw,he⟩ := (inventory_mem (hs s hs') _).mp ht
    exact ⟨he ▸ legal_run (hs s hs') w,
      bound (hs s hs') ⟨w,hw,he⟩ (hc s hs')⟩

theorem prefix_spec (ws : List (List Move)) (n : Nat)
    (hlen : ∀ w ∈ ws, w.length ≤ n)
    (hd : (ws.map (fun w => score (run solved w))).Nodup) :
    (forest (ws.map (run solved))).Nodup ∧
      (forest (ws.map (run solved))).length = ws.length * 933120 ∧
      ∀ t ∈ forest (ws.map (run solved)), legal t ∧ within t (11 + n) :=
  invariant_prefix_spec score (fun h => score_reaches h) ws n hlen hd

theorem selected_spec (n : Nat) :
    (forest (selectedAnchors n)).Nodup ∧
      (forest (selectedAnchors n)).length =
        (select (shortWords n)).length * 933120 ∧
      ∀ t ∈ forest (selectedAnchors n), legal t ∧ within t (11 + n) :=
  prefix_spec (select (shortWords n)) n
    (fun w hw => shortWords_length n w (select_subset _ _ hw))
    (select_nodup (shortWords n))

/-- Concrete bounded controls for the parameterized selector. -/
theorem selected_two_count : (select (shortWords 2)).length = 57 := by
  decide +kernel

theorem selected_two :
    (forest (selectedAnchors 2)).Nodup ∧
      (forest (selectedAnchors 2)).length = 53187840 ∧
      ∀ t ∈ forest (selectedAnchors 2), legal t ∧ within t 13 := by
  obtain ⟨hn,hl,h⟩ := selected_spec 2
  rw [selected_two_count] at hl
  exact ⟨hn,hl,h⟩

theorem selected_three_count : (select (shortWords 3)).length = 173 := by
  decide +kernel

theorem selected_three :
    (forest (selectedAnchors 3)).Nodup ∧
      (forest (selectedAnchors 3)).length = 161429760 ∧
      ∀ t ∈ forest (selectedAnchors 3), legal t ∧ within t 14 := by
  obtain ⟨hn,hl,h⟩ := selected_spec 3
  rw [selected_three_count] at hl
  exact ⟨hn,hl,h⟩

/-- Exact orbit ownership. This predicate-valued key is a logical
    specification. A practical checker must supply a finite encoding. -/
def orbitClass (s : State) : State → Prop := Reaches s

theorem orbitClass_eq {s t : State} : orbitClass s = orbitClass t ↔ Reaches s t := by
  constructor
  · intro h
    have self : Reaches t t := ⟨[],by simp,rfl⟩
    have ht : orbitClass t t := self
    rw [← h] at ht
    exact ht
  · intro h
    funext u
    apply propext
    exact ⟨fun hu => reaches_trans (reaches_symm h) hu,
      fun hu => reaches_trans h hu⟩

/-- A physical B key with an explicit charged word. -/
def shortKey (d : Nat) (z : Shell.Index × Edge) : Prop :=
  ∃ u : List Shift, u.length ≤ d ∧ cWord u = Shell.perm z.1 ∧ eWord u = z.2

/-- Exact physical radius test. A short key exists precisely when a
    legal anchor can reach the endpoint by a B word within the budget.
    This does not assume the native shell bitset is complete. -/
def radius (s t : State) (d : Nat) : Prop :=
  ∃ w : List Move, (∀ m ∈ w, onB m) ∧ w.length ≤ d ∧ run s w = t

theorem radius_keys {s t : State} (hs : legal s) (d : Nat) :
    radius s t d ↔ ∃ z : Shell.Index × Edge, shortKey d z ∧ atKey s z = t := by
  constructor
  · rintro ⟨w,hw,hd,he⟩
    obtain ⟨u,hu⟩ := lift_word w hw
    obtain ⟨c,hc⟩ := Shell.represented HA.valid u
    refine ⟨(c,eWord u), ⟨u,?_,hc.symm,rfl⟩, ?_⟩
    · have hlen := congrArg List.length hu
      simp only [List.length_map] at hlen
      omega
    · unfold atKey
      rw [← he, ← hu]
      exact same_run ((wordAt_spec c _).2.1.trans hc)
        (wordAt_spec c _).2.2 s (bounded_legal hs)
  · rintro ⟨z,⟨u,hu,hc,he⟩,hz⟩
    refine ⟨u.map bmove, ?_, by simpa using hu, ?_⟩
    · intro m hm
      obtain ⟨k,_,rfl⟩ := List.mem_map.mp hm
      exact bmove_onB k
    · rw [← hz]
      unfold atKey
      exact same_run (hc.trans (wordAt_spec _ _).2.1.symm)
        (he.trans (wordAt_spec _ _).2.2.symm) s (bounded_legal hs)

/-- A certified shell bit supplies the explicit short word used by the
    variable-price theorem. The bit is a sufficient test. -/
theorem shortKey_hit (d : Nat) (hd : d < 12) (z : Shell.Index × Edge)
    (hit : (Shell.reach z.1).testBit (Shell.addr d z.2) = true) :
    shortKey d z :=
  CheckerSideSwap.priced d hd z.1 z.2 hit

theorem priced_bound {s : State} (hs : legal s) (z : Shell.Index × Edge)
    {d n : Nat} (hz : shortKey d z) (hs' : within s n) :
    within (atKey s z) (d + n) := by
  obtain ⟨u,hu,hc,he⟩ := hz
  have eq : run s (u.map bmove) = atKey s z := by
    unfold atKey
    exact same_run (hc.trans (wordAt_spec _ _).2.1.symm)
      (he.trans (wordAt_spec _ _).2.2.symm) s (bounded_legal hs)
  refine prepend (n := n) (u := ArrivalUnion.back (u.map bmove)) ?_ ?_
  · rw [← eq, ArrivalUnion.undo]
    exact hs'
  · rw [back_length, List.length_map]
    omega

/-- A key list may have a different radius for every prefix. The supplied
    word is charged individually. No full diameter is charged to short keys. -/
def pricedForest (ps : List (List Move × List (Shell.Index × Edge))) : List State :=
  ps.flatMap fun p => p.2.map (atKey (run solved p.1))

private theorem map_inj_mem' {α β : Type} (f : α → β) (xs : List α)
    (hd : (xs.map f).Nodup) {u v : α} (hu : u ∈ xs) (hv : v ∈ xs)
    (he : f u = f v) : u = v := by
  induction xs with
  | nil => simp at hu
  | cons a xs ih =>
    obtain ⟨ha,ht⟩ := List.nodup_cons.mp hd
    rcases List.mem_cons.mp hu with hu | hu
    · subst u
      rcases List.mem_cons.mp hv with hv | hv
      · exact hv.symm
      · exact (ha (List.mem_map.mpr ⟨v,hv,he.symm⟩)).elim
    · rcases List.mem_cons.mp hv with hv | hv
      · subst v
        exact (ha (List.mem_map.mpr ⟨u,hu,he⟩)).elim
      · exact ih ht hu hv

theorem priced_forest_spec {κ : Type} (key : State → κ) (k : Nat)
    (invariant : ∀ {s t}, Reaches s t → key s = key t)
    (ps : List (List Move × List (Shell.Index × Edge)))
    (sep : (ps.map (fun p => key (run solved p.1))).Nodup)
    (keys : ∀ p ∈ ps, p.2.Nodup)
    (cost : ∀ p ∈ ps, ∀ z ∈ p.2,
      ∃ d, shortKey d z ∧ d + p.1.length ≤ k) :
    (pricedForest ps).Nodup ∧
      (pricedForest ps).length = (ps.map (fun p => p.2.length)).sum ∧
      ∀ t ∈ pricedForest ps, legal t ∧ within t k := by
  classical
  have hn : ps.Nodup := nodup_of_map' _ _ sep
  have hs (p : List Move × List (Shell.Index × Edge)) : legal (run solved p.1) :=
    ⟨p.1,rfl⟩
  have hr {p : List Move × List (Shell.Index × Edge)} (z : Shell.Index × Edge) : Reaches (run solved p.1) (atKey (run solved p.1) z) :=
    atKey_reaches _ _
  have hnd : (pricedForest ps).Nodup := by
    unfold pricedForest
    apply ArrivalUnion.FiniteImages.flat_nodup
    · intro p hp
      apply List.pairwise_map.mpr
      exact (keys p hp).imp (fun h eq => h (atKey_injective (hs p) eq))
    · intro p hp q hq ne a ha b hb eq
      obtain ⟨z,_,hz⟩ := List.mem_map.mp ha
      obtain ⟨v,_,hv⟩ := List.mem_map.mp hb
      have h : Reaches (run solved p.1) (run solved q.1) :=
        reaches_trans (hr z) (reaches_trans
          (show Reaches (atKey (run solved p.1) z) (atKey (run solved q.1) v) from
            ⟨[],by simp,by
              have e : atKey (run solved p.1) z = atKey (run solved q.1) v :=
                hz.trans (eq.trans hv.symm)
              change atKey (run solved p.1) z = _
              exact e⟩)
          (reaches_symm (hr v)))
      exact ne (map_inj_mem' _ _ sep hp hq (invariant h))
    · exact hn
  refine ⟨hnd, ?_, ?_⟩
  · unfold pricedForest
    rw [List.length_flatMap]
    simp only [List.length_map]
  · intro t ht
    obtain ⟨p,hp,ht⟩ := List.mem_flatMap.mp ht
    obtain ⟨z,hz,rfl⟩ := List.mem_map.mp ht
    obtain ⟨d,hd,hc⟩ := cost p hp z hz
    have hbase : within (run solved p.1) p.1.length := by
      exact ⟨ArrivalUnion.back p.1,by simpa only [back_length] using (Nat.le_refl p.1.length),by
        rw [ArrivalUnion.undo]
        exact solved_goal⟩
    have h := priced_bound (hs p) z hd hbase
    exact ⟨by
      obtain ⟨w,hw,he⟩ := hr (p := p) z
      exact he ▸ legal_run (hs p) w, weaken h hc⟩

/-- Exact orbit ownership can replace the coarse ring-sum separator.
    This rule is useful when a separate finite key proves disjointness. -/
theorem priced_class_spec (k : Nat)
    (ps : List (List Move × List (Shell.Index × Edge)))
    (apart : ∀ p ∈ ps, ∀ q ∈ ps, p ≠ q →
      ¬ Reaches (run solved p.1) (run solved q.1))
    (unique : ps.Nodup)
    (keys : ∀ p ∈ ps, p.2.Nodup)
    (cost : ∀ p ∈ ps, ∀ z ∈ p.2,
      ∃ d, shortKey d z ∧ d + p.1.length ≤ k) :
    (pricedForest ps).Nodup ∧
      (pricedForest ps).length = (ps.map (fun p => p.2.length)).sum ∧
      ∀ t ∈ pricedForest ps, legal t ∧ within t k := by
  classical
  apply priced_forest_spec orbitClass k (fun h => orbitClass_eq.mpr h) ps
    _ keys cost
  apply List.pairwise_map.mpr
  exact unique.imp_of_mem (fun hp hq ne eq => apart _ hp _ hq ne (orbitClass_eq.mp eq))

/-- Ring sums give one concrete separator for the generic priced rule. -/
theorem priced_ring_spec (k : Nat)
    (ps : List (List Move × List (Shell.Index × Edge)))
    (sep : (ps.map (fun p => score (run solved p.1))).Nodup)
    (keys : ∀ p ∈ ps, p.2.Nodup)
    (cost : ∀ p ∈ ps, ∀ z ∈ p.2,
      ∃ d, shortKey d z ∧ d + p.1.length ≤ k) :
    (pricedForest ps).Nodup ∧
      (pricedForest ps).length = (ps.map (fun p => p.2.length)).sum ∧
      ∀ t ∈ pricedForest ps, legal t ∧ within t k :=
  priced_forest_spec score k (fun h => score_reaches h) ps sep keys cost

#print axioms radius_keys
#print axioms shortKey_hit
#print axioms priced_forest_spec
#print axioms priced_ring_spec
#print axioms priced_class_spec
#print axioms score_reaches
#print axioms selected_three
#print axioms selected_two
#print axioms selected_spec
#print axioms forest_spec
#print axioms two_anchors
end
end Fto.Construct23.BOrbitForest
