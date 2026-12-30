import Fto.Reduction
import Fto.Algebra
import Fto.Orbit

/- The raw AE quotient on both checkerboards. False selects R,L,U,B.
   Edge cycles act on original piece names, never on occupied positions.
   Illegal states are allowed in this definition. On an edge site all
   invalid names are treated as a single extra symbol. -/
namespace Fto.Projection
open Algebra
abbrev Face := Fin 4
abbrev Trit := Fin 3
abbrev Shifts := Face → Trit

def edge (j : Site) := 24 ≤ j.val ∧ j.val < 36
def centre (b : Side) (j : Site) :=
  if b then (45 ≤ j.val ∧ j.val < 51) ∨ 54 ≤ j.val
  else (36 ≤ j.val ∧ j.val < 45) ∨ (51 ≤ j.val ∧ j.val < 54)
instance (j : Site) : Decidable (edge j) := by unfold edge; infer_instance
instance (b j) : Decidable (centre b j) := by unfold centre; infer_instance

def piece (b : Side) (f : Face) (i : Trit) : Site :=
  if b then Fin.ofNat 60 ((0x201e1c221a19211b18231f1d : Nat) >>> (8*(3*f.val+i.val)) % 256)
  else ringSite 0 f i

def faceMove (b : Side) (f : Face) : Move :=
  if b then Fin.ofNat 16 ((0x07060403 : Nat) >>> (8*f.val) % 256)
  else move (Fin.ofNat 8 f.val)

set_option maxHeartbeats 4000000

theorem cycles : ∀ b f i, edge (piece b f i) ∧
    solved (piece b f i) = (piece b f i).val ∧
    src (faceMove b f) (piece b f i) = piece b f (i+1) := by decide +kernel

theorem complete : ∀ b j, edge j → ∃ f i, piece b f i = j := by decide +kernel

theorem distinct : ∀ b f i g k, piece b f i = piece b g k → f = g ∧ i = k := by
  decide +kernel

theorem stable : ∀ b m j, (edge j → edge (src m j)) ∧
    (centre b j → centre b (src m j)) := by decide +kernel

theorem validEdge {s : State} (h : legal s) (j : Site) (hj : edge j) :
    ∃ k : Site, edge k ∧ s j = k.val := by
  obtain ⟨w,rfl⟩ := h
  rw [← List.reverse_reverse w]
  generalize w.reverse = u
  induction u generalizing j with
  | nil =>
    obtain ⟨f,i,rfl⟩ := complete false j hj
    exact ⟨_,hj,(cycles false f i).2.1⟩
  | cons m u ih =>
    rw [List.reverse_cons, run_append]
    exact ih _ ((stable false m j).1 hj)

def Same (b : Side) (s t : State) :=
  (∀ j, centre b j → s j = t j) ∧
  ∃ d : Shifts, ∀ j, edge j → ∀ f i,
    s j = (piece b f i).val ↔ t j = (piece b f (i + d f)).val

variable {b : Side} {s t u : State}

theorem Same.refl (b s) : Same b s s :=
  ⟨fun _ _ => rfl,fun _ => 0,fun _ _ _ i => by rw [Fin.add_zero]⟩

theorem Same.symm (h : Same b s t) : Same b t s := by
  obtain ⟨hc,d,hd⟩ := h
  refine ⟨fun j hj => (hc j hj).symm,fun f => -d f,fun j hj f i => ?_⟩
  have eq : ∀ a c : Trit, a + -c + c = a := by decide +kernel
  have ht := (hd j hj f (i + -d f)).symm
  rw [eq] at ht
  exact ht

theorem Same.trans (h : Same b s t) (g : Same b t u) : Same b s u := by
  obtain ⟨hc,d,hd⟩ := h
  obtain ⟨kc,e,he⟩ := g
  refine ⟨fun j hj => (hc j hj).trans (kc j hj),fun f => d f + e f,fun j hj f i => ?_⟩
  rw [← tri_assoc]
  exact (hd j hj f i).trans (he j hj f _)

theorem Same.turn (h : Same b s t) (m : Move) : Same b (step s m) (step t m) := by
  obtain ⟨hc,d,hd⟩ := h
  exact ⟨fun j hj => hc _ ((stable b m j).2 hj),d,fun j hj => hd _ ((stable b m j).1 hj)⟩

def relation (b : Side) : Setoid State :=
  ⟨Same b, Same.refl b, Same.symm, Same.trans⟩

abbrev AE (b : Side) := Quotient (relation b)
def project (b : Side) (s : State) : AE b := Quotient.mk _ s
def turn (m : Move) : AE b → AE b :=
  Quotient.lift (fun s => project b (step s m)) (fun _ _ h => Quotient.sound (Same.turn h m))

theorem exactProjection : project b s = project b t ↔ Same b s t :=
  ⟨fun h => Quotient.exact h, fun h => Quotient.sound h⟩

theorem descends (b s m) : turn m (project b s) = project b (step s m) := rfl

def adj (p q : AE b) := ∃ m, turn m p = q

theorem lifts {q : AE b} (h : adj (project b s) q) :
    ∃ m, project b (step s m) = q := h

/- Add changes of frame, including checkerboard exchange. The orbit
   relation is the equivalence closure, so no enumeration of the group
   or choice of a canonical frame is required for path lifting. -/
abbrev Point := Side × State

def advance (x : Point) (m : Move) : Point := (x.1,step x.2 m)
def exchange (k : Orbit.Generator) (b : Side) := if k = 5 then !b else b

theorem frames : ∀ k b j, (edge (Orbit.pos k j) ↔ edge j) ∧
    (centre b (Orbit.pos k j) ↔ centre (exchange k b) j) := by decide +kernel

theorem onto : ∀ k n, ∃ m, Orbit.mv k m = n := by decide +kernel

inductive Related : Point → Point → Prop
  | raw {b : Side} {s t : State} : Same b s t → Related (b,s) (b,t)
  | frame (k : Orbit.Generator) (b : Side) (s : State) : Related (b,s) (exchange k b,Orbit.act k s)
  | symm {x y : Point} : Related x y → Related y x
  | trans {x y z : Point} : Related x y → Related y z → Related x z

theorem Related.refl (x : Point) : Related x x := .raw (Same.refl _ _)

def Simulates (x y : Point) := ∀ m, ∃ n, Related (advance x m) (advance y n)

theorem Simulates.trans {x y z} (h : Simulates x y) (g : Simulates y z) : Simulates x z := by
  intro m
  obtain ⟨n,hn⟩ := h m
  obtain ⟨p,hp⟩ := g n
  exact ⟨p,hn.trans hp⟩

theorem Related.both {x y} (h : Related x y) : Simulates x y ∧ Simulates y x := by
  induction h with
  | raw hr =>
    exact ⟨fun m => ⟨m,.raw (hr.turn m)⟩,fun m => ⟨m,.raw (hr.symm.turn m)⟩⟩
  | frame k b s =>
    have f : ∀ m, Related (advance (b,s) m)
        (advance (exchange k b,Orbit.act k s) (Orbit.mv k m)) := by
      intro m
      have e : Orbit.act k (step s m) = step (Orbit.act k s) (Orbit.mv k m) :=
        Orbit.equiv k s [m]
      change Related (b,step s m) (exchange k b,step (Orbit.act k s) (Orbit.mv k m))
      rw [← e]
      exact .frame _ _ _
    refine ⟨fun m => ⟨_,f m⟩,fun n => ?_⟩
    obtain ⟨m,rfl⟩ := onto k n
    exact ⟨m,(f m).symm⟩
  | symm _ ih => exact ih.symm
  | trans _ _ a c => exact ⟨a.1.trans c.1,c.2.trans a.2⟩

def orbitRelation : Setoid Point :=
  ⟨Related, Related.refl, Related.symm, Related.trans⟩
abbrev Class := Quotient orbitRelation
def canon (x : Point) : Class := Quotient.mk _ x

theorem sameClass {x y} : canon x = canon y ↔ Related x y :=
  ⟨fun h => Quotient.exact h,fun h => Quotient.sound h⟩

def neighbor (p q : Class) := ∃ x m, canon x = p ∧ canon (advance x m) = q

theorem liftClass {x q} (h : neighbor (canon x) q) :
    ∃ m, canon (advance x m) = q := by
  obtain ⟨y,n,hy,rfl⟩ := h
  obtain ⟨m,hm⟩ := (sameClass.mp hy).both.1 n
  exact ⟨m,sameClass.mpr hm.symm⟩

/-- A slot index needs to separate and identify exactly these classes
    on legal states. Each used table edge needs only one physical witness.
    This is an interface, not a verification of the external slot map. -/
structure Matches (a : Atlas) : Prop where
  index : ∀ b c s t, legal s → legal t →
    (a.project s b = a.project t c ↔ Related (b,s) (c,t))
  witness : ∀ p q, a.adj p q → ∃ b s m, legal s ∧ a.project s b = p ∧
    a.project (step s m) b = q

theorem Matches.lifts {a : Atlas} (h : Matches a) : a.lifts := by
  intro s b q hs hadj
  obtain ⟨c,t,n,ht,he,rfl⟩ := h.witness _ _ hadj
  obtain ⟨m,hm⟩ := ((h.index c b t s ht hs).mp he).both.1 n
  exact ⟨m,(h.index b c _ _ (legal_run hs [m]) (legal_run ht [n])).mpr hm.symm⟩

/- Realizing the hidden edge choices. Prefix a generating word with face
   turns from the chosen checkerboard. This changes the original edge
   names and may change the forgotten pieces, but leaves the selected
   solved centre colours alone. -/
def encode (d : Shifts) : Edge :=
  Fin.ofNat 81 ((d 0).val + 3*((d 1).val + 3*((d 2).val + 3*(d 3).val)))

theorem decoded (d : Shifts) : offset (encode d) = d := by
  have h : ∀ a b c e : Trit, ∀ f : Face,
      offset (Fin.ofNat 81 (a.val + 3*(b.val + 3*(c.val + 3*e.val)))) f =
      (if f = 0 then a else if f = 1 then b else if f = 2 then c else e) := by decide +kernel
  funext f
  unfold encode
  rw [h]
  rcases (by decide : ∀ g : Face, g = 0 ∨ g = 1 ∨ g = 2 ∨ g = 3) f with rfl|rfl|rfl|rfl <;> rfl

theorem encoded : ∀ e, encode (offset e) = e := by decide +kernel

def spin (b : Side) (f : Face) (a : Trit) :=
  List.replicate a.val (faceMove b f)

theorem spinCentre : ∀ b f a j, centre b j → run solved (spin b f a) j = solved j := by
  decide +kernel

def pull (w : List Move) (j : Site) := w.foldr src j

theorem readPull (w : List Move) (s : State) (j : Site) : run s w j = s (pull w j) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact ih (step s m)

theorem spinEdge : ∀ b f a g i, pull (spin b f a) (piece b g i) =
    piece b g (i + (if g = f then a else 0)) := by decide +kernel

def setup (b : Side) (d : Shifts) :=
  spin b 0 (d 0) ++ (spin b 1 (d 1) ++ (spin b 2 (d 2) ++ spin b 3 (d 3)))

theorem setupEdge (b d g i) :
    run solved (setup b d) (piece b g i) = (piece b g (i + d g)).val := by
  rw [readPull,setup]
  have app : ∀ x y j, pull (x ++ y) j = pull x (pull y j) := fun _ _ _ => List.foldr_append
  simp only [app,spinEdge]
  rcases (by decide : ∀ f : Face, f = 0 ∨ f = 1 ∨ f = 2 ∨ f = 3) g with rfl|rfl|rfl|rfl <;>
    simp [Fin.add_zero,(cycles _ _ _).2.1]

theorem pullStable (b : Side) (w : List Move) (j : Site) :
    (edge j → edge (pull w j)) ∧ (centre b j → centre b (pull w j)) := by
  induction w with
  | nil => exact ⟨id,id⟩
  | cons m w ih =>
    exact ⟨fun h => (stable b m _).1 (ih.1 h),fun h => (stable b m _).2 (ih.2 h)⟩

def sameCentre (b : Side) (s t : State) := ∀ j, centre b j → s j = t j

theorem sameCentre.append {x y : List Move} (hx : sameCentre b (run solved x) solved)
    (hy : sameCentre b (run solved y) solved) : sameCentre b (run solved (x ++ y)) solved := by
  intro j hj
  rw [run_append,readPull y,hx _ ((pullStable b y j).2 hj),← readPull y solved j]
  exact hy _ hj

theorem setupCentre (b d) : sameCentre b (run solved (setup b d)) solved :=
  sameCentre.append (spinCentre _ _ _) (sameCentre.append (spinCentre _ _ _)
    (sameCentre.append (spinCentre _ _ _) (spinCentre _ _ _)))

theorem pullOnto (w : List Move) (j : Site) (hj : edge j) :
    ∃ k, edge k ∧ pull w k = j := by
  induction w generalizing j with
  | nil => exact ⟨j,hj,rfl⟩
  | cons m w ih =>
    obtain ⟨k,hk,he⟩ := ih _ ((stable false (inverse m) j).1 hj)
    exact ⟨k,hk,(congrArg (src m) he).trans (undo_src m j)⟩

def variant (b : Side) (w : List Move) (e : Edge) :=
  run solved (setup b (offset e) ++ w)

theorem variantRead (b w e j f i) (h : pull w j = piece b f i) :
    variant b w e j = (piece b f (i + offset e f)).val := by
  rw [variant,run_append,readPull w,h,setupEdge]

theorem variation (b w e) : Same b (run solved w) (variant b w e) := by
  constructor
  · intro j hj
    rw [variant,run_append,readPull w,readPull w]
    exact (setupCentre b _ _ ((pullStable b w j).2 hj)).symm
  refine ⟨offset e,fun j hj f i => ?_⟩
  obtain ⟨g,k,hk⟩ := complete b _ ((pullStable b w j).1 hj)
  rw [variantRead _ _ _ _ _ _ hk.symm,readPull w,← hk,(cycles _ _ _).2.1]
  constructor
  · intro he
    obtain ⟨rfl,rfl⟩ := distinct _ _ _ _ _ (Fin.ext he)
    rfl
  · intro he
    obtain ⟨rfl,hm⟩ := distinct _ _ _ _ _ (Fin.ext he)
    have cancel : ∀ x y z : Trit, x + z = y + z → x = y := by decide +kernel
    rw [cancel _ _ _ hm]

def sameEdges (s t : State) := ∀ j, edge j → s j = t j

theorem separate (b w e e') (h : sameEdges (variant b w e) (variant b w e')) : e = e' := by
  have he : offset e = offset e' := by
    funext f
    obtain ⟨j,hj,hp⟩ := pullOnto w _ (cycles b f 0).1
    have eq := h j hj
    rw [variantRead _ _ _ _ _ _ hp,variantRead _ _ _ _ _ _ hp] at eq
    have hi := (distinct _ _ _ _ _ (Fin.ext eq)).2
    simpa using hi
  exact (encoded e).symm.trans ((congrArg encode he).trans (encoded e'))

/-- Every legal raw AE class has exactly 81 different edge arrangements.
    Enumeration is independent of which generating word witnesses legality
    in the sense that it exhausts the same collection without repeats. -/
theorem eightyOne (b : Side) (hs : legal s) :
    ∃ v : Edge → State,
      (∀ e, legal (v e) ∧ project b s = project b (v e)) ∧
      (∀ e e', sameEdges (v e) (v e') → e = e') ∧
      ∀ t, project b s = project b t → ∃ e, sameEdges (v e) t := by
  obtain ⟨w,rfl⟩ := hs
  refine ⟨variant b w,fun e => ⟨⟨_,rfl⟩,exactProjection.mpr (variation b w e)⟩,
    separate b w,fun t ht => ?_⟩
  obtain ⟨_,d,hd⟩ := exactProjection.mp ht
  refine ⟨encode d,fun j hj => ?_⟩
  obtain ⟨f,i,hp⟩ := complete b _ ((pullStable b w j).1 hj)
  rw [variantRead _ _ _ _ _ _ hp.symm,decoded]
  exact ((hd j hj f i).mp (by rw [readPull w,← hp,(cycles _ _ _).2.1])).symm

end Fto.Projection
