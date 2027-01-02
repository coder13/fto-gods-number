import Fto.Frames
import Fto.Symmetry
import Fto.Projection
import Fto.EdgeSites

/-! Propagate a witnessed set through a quotient edge graph. A single
    symmetry transports the entire physical row before the turn is applied. -/
namespace Fto.Construct23.OrbitMaximum
open Fto

def bounded (s : State) := ∀ i, s i < 60

private theorem legal_generator (k : Orbit.Generator) {s : State} (hs : legal s) :
    legal (Orbit.act k s) := by
  have f0 : Orbit.frame 0 = solved := by
    funext i
    have h : ∀ j : Site, Orbit.frame 0 j = solved j := by decide +kernel
    exact h i
  have fixed : Orbit.act k solved = Orbit.frame (Orbit.rot k 0) := by
    funext i
    have h := Orbit.correct k 0 i
    simpa only [f0] using h
  obtain ⟨w, rfl⟩ := hs
  obtain ⟨v, hv⟩ := Physical.Frames.reachable (Orbit.rot k 0)
  exact ⟨v ++ w.map (Orbit.mv k), by rw [run_append, hv, ← fixed, ← Orbit.equiv]⟩

theorem legal_symmetry {s : State} (hs : legal s) (g : Symmetry.Index) :
    legal (Symmetry.act g s) := by
  have h := Symmetry.generated (Symmetry.legal_labels hs) g
  have aux : ∀ t, Orbit.From (· = s) t → legal t := by
    intro t ht
    induction ht with
    | start he => exact he ▸ hs
    | change k _ ih => exact legal_generator k ih
  exact aux _ h

private def reverseGen (k : Orbit.Generator) (s : State) :=
  if k.val = 0 ∨ k.val = 2 then Orbit.act k (Orbit.act k s) else Orbit.act k s
private def reversePos (k : Orbit.Generator) (i : Site) :=
  if k.val = 0 ∨ k.val = 2 then Orbit.pos k (Orbit.pos k i) else Orbit.pos k i

private theorem generator_cancel (k : Orbit.Generator) (u : State) (hu : bounded u) :
    reverseGen k (Orbit.act k u) = u := by
  have ip : ∀ g i, Orbit.pos g (reversePos g i) = i := by decide +kernel
  have ic : ∀ (g : Orbit.Generator) (j : Site), if g.val = 0 ∨ g.val = 2 then
    Orbit.col g (Orbit.col g (Orbit.col g j.val)) = j.val else
    Orbit.col g (Orbit.col g j.val) = j.val := by decide +kernel
  funext i
  have p := ip k i
  have c := ic k ⟨u i, hu i⟩
  unfold reversePos at p
  unfold reverseGen
  split <;> rename_i e <;> simp only [e, ↓reduceIte] at p c <;>
    unfold Orbit.act <;> rw [p] <;> exact c

private theorem generator_injective (k : Orbit.Generator) {s t : State}
    (hs : bounded s) (ht : bounded t) (eq : Orbit.act k s = Orbit.act k t) : s = t := by
  simpa only [generator_cancel k s hs, generator_cancel k t ht] using congrArg (reverseGen k) eq

-- A breadth-first parent certificate for the 576 native index entries.
-- Every parent transition and decreasing rank is checked below.
private def parents : Array (Nat × Nat × Nat) := #[
  (0,0,0), (0,2,1), (0,3,1), (0,4,1), (0,5,1), (1,2,2), (1,3,2), (1,4,2), (1,5,2), (2,2,2), (2,4,2), (2,5,2), (3,2,2), (3,5,2), (4,2,2), (4,4,2), (5,3,3), (5,5,3), (6,2,3), (6,4,3), (6,5,3), (7,5,3), (8,2,3), (8,4,3), (9,2,3), (9,3,3), (9,4,3), (10,2,3), (12,3,3), (12,5,3), (13,2,3), (14,2,3), (14,3,3), (14,4,3), (16,2,4), (17,2,4), (17,4,4), (18,2,4), (18,4,4), (19,2,4), (21,2,4), (22,3,4), (25,4,4), (26,5,4), (30,3,4), (34,4,5), (35,3,5), (40,3,5), (0,0,1), (48,2,2), (2,0,2), (3,0,2), (4,0,2), (49,2,3), (6,0,3), (7,0,3), (8,0,3), (50,2,3), (10,0,3), (11,0,3), (51,2,3), (13,0,3), (52,2,3), (15,0,3), (16,0,4), (17,0,4), (54,2,4), (19,0,4), (20,0,4), (21,0,4), (56,2,4), (23,0,4), (57,2,4), (25,0,4), (26,0,4), (58,2,4), (28,0,4), (29,0,4), (61,2,4), (62,2,4), (446,3,4), (33,0,4), (64,2,5), (65,2,5), (36,0,5), (66,2,5), (38,0,5), (67,2,5), (69,2,5), (454,3,5), (42,0,5), (43,0,5), (462,3,5), (45,0,6), (467,3,6), (472,3,6), (0,1,1), (1,1,2), (96,3,2), (96,4,2), (96,5,2), (5,1,3), (97,3,3), (97,4,3), (97,5,3), (9,1,3), (98,4,3), (98,5,3), (12,1,3), (99,5,3), (14,1,3), (100,4,3), (101,3,4), (101,5,4), (18,1,4), (102,4,4), (102,5,4), (103,5,4), (22,1,4), (104,4,4), (24,1,4), (105,3,4), (105,4,4), (27,1,4), (108,3,4), (108,5,4), (30,1,4), (31,1,4), (110,3,4), (110,4,4), (544,2,5), (545,2,5), (113,4,5), (546,2,5), (114,4,5), (547,2,5), (549,2,5), (118,3,5), (121,4,5), (122,5,5), (126,3,5), (130,4,6), (131,3,6), (136,3,6), (48,0,2), (144,2,3), (50,0,3), (48,4,2), (52,0,3), (145,2,4), (54,0,4), (49,4,3), (56,0,4), (146,2,4), (50,4,3), (290,5,4), (147,2,3), (291,5,4), (148,2,4), (52,4,3), (64,0,5), (65,0,5), (150,2,5), (54,4,4), (294,5,5), (295,5,5), (152,2,5), (56,4,4), (153,2,5), (345,3,5), (57,4,4), (154,2,4), (348,3,5), (159,2,4), (157,2,5), (77,4,5), (350,3,5), (62,4,4), (160,2,6), (161,2,6), (65,4,5), (162,2,6), (66,4,5), (163,2,5), (165,2,6), (358,3,6), (73,4,5), (314,5,5), (366,3,5), (82,4,6), (371,3,7), (376,3,6), (48,1,2), (49,1,3), (240,3,3), (51,1,3), (52,1,3), (53,1,4), (241,3,4), (535,0,4), (433,5,4), (434,2,3), (290,4,4), (434,5,3), (60,1,4), (61,1,4), (436,2,4), (292,4,4), (245,3,5), (437,5,5), (438,2,4), (294,4,5), (438,5,4), (549,0,5), (440,2,5), (296,4,5), (441,2,5), (249,3,5), (554,0,5), (442,2,4), (252,3,5), (444,5,5), (445,2,5), (446,2,4), (254,3,5), (302,4,5), (448,2,5), (449,2,6), (460,5,5), (450,2,6), (267,3,6), (451,2,5), (453,2,6), (464,2,5), (460,2,5), (458,5,6), (470,5,6), (474,2,6), (473,2,6), (475,2,6), (96,0,2), (192,2,3), (192,3,3), (99,0,3), (48,5,2), (193,2,4), (193,3,4), (103,0,4), (49,5,3), (194,2,4), (106,0,4), (50,5,3), (195,2,4), (51,5,3), (446,1,4), (388,4,4), (197,3,5), (53,5,4), (198,2,5), (199,3,5), (54,5,4), (55,5,4), (454,1,5), (392,4,5), (201,2,4), (201,3,4), (393,4,5), (202,2,5), (204,3,5), (60,5,4), (75,5,5), (206,2,5), (206,3,5), (129,0,5), (208,2,6), (209,2,6), (76,5,5), (210,2,5), (219,3,5), (211,2,6), (213,2,6), (72,5,5), (81,5,5), (74,5,5), (86,5,6), (231,3,6), (85,5,6), (235,2,7), (144,1,3), (145,1,4), (434,0,3), (192,4,3), (144,5,3), (149,1,5), (438,0,4), (193,4,4), (145,5,4), (386,2,5), (194,4,4), (388,3,4), (156,1,4), (147,5,3), (388,2,4), (154,5,4), (448,0,5), (149,5,5), (390,2,6), (198,4,5), (392,3,5), (151,5,4), (392,2,5), (200,4,5), (393,2,5), (393,3,5), (201,4,4), (394,2,5), (460,0,5), (156,5,4), (171,5,5), (398,2,6), (464,0,5), (206,4,5), (400,2,7), (401,2,6), (209,4,6), (402,2,6), (210,4,5), (403,2,6), (405,2,6), (416,2,6), (177,5,5), (170,5,5), (414,3,6), (226,4,6), (425,2,7), (424,3,7), (192,0,3), (288,2,4), (144,3,3), (432,4,4), (388,1,4), (289,2,5), (145,3,4), (433,4,4), (385,5,5), (290,2,4), (434,4,3), (203,0,4), (291,2,4), (387,5,4), (292,2,4), (436,4,4), (149,3,5), (389,5,6), (294,2,5), (438,4,4), (212,0,5), (391,5,5), (296,2,5), (440,4,5), (297,2,6), (153,3,5), (441,4,5), (411,1,5), (156,3,4), (303,2,5), (301,2,4), (302,2,5), (158,3,5), (446,4,4), (304,2,6), (305,2,6), (173,3,5), (306,2,7), (171,3,5), (307,2,6), (309,2,5), (408,5,6), (457,4,5), (464,4,5), (174,3,6), (183,3,6), (421,5,7), (331,2,6), (240,0,3), (336,2,4), (288,3,4), (240,4,3), (244,0,3), (337,2,5), (289,3,5), (241,4,4), (248,0,4), (338,2,4), (242,4,4), (338,5,4), (348,1,5), (251,4,4), (350,1,5), (244,4,3), (293,3,6), (257,0,5), (342,2,5), (246,4,5), (342,5,5), (343,5,5), (358,1,6), (248,4,4), (345,2,5), (265,0,5), (249,4,5), (346,2,4), (300,3,5), (348,5,5), (366,1,5), (350,2,5), (302,3,5), (254,4,5), (352,2,6), (353,2,7), (257,4,5), (354,2,6), (258,4,6), (355,2,5), (357,2,6), (310,3,6), (265,4,5), (362,5,6), (281,4,6), (378,2,6), (323,3,7), (379,2,6), (240,1,3), (240,2,3), (48,3,2), (336,4,4), (192,5,3), (241,2,4), (49,3,3), (337,4,5), (193,5,4), (242,2,4), (51,3,3), (52,3,3), (243,2,4), (195,5,4), (244,2,3), (61,3,4), (53,3,4), (197,5,5), (246,2,5), (55,3,4), (56,3,4), (199,5,5), (248,2,4), (69,3,5), (264,1,5), (57,3,4), (345,4,5), (250,2,5), (60,3,4), (255,2,5), (253,2,4), (254,2,5), (62,3,4), (350,4,5), (256,2,6), (257,2,5), (77,3,5), (258,2,6), (75,3,5), (259,2,6), (261,2,5), (70,3,5), (74,3,5), (81,3,5), (78,3,5), (87,3,6), (83,3,6), (88,3,6), (288,0,4), (96,2,2), (290,0,4), (291,0,4), (292,0,4), (97,2,3), (481,3,3), (529,4,4), (481,5,3), (98,2,3), (530,4,5), (484,3,5), (99,2,3), (301,0,4), (100,2,3), (493,3,5), (485,3,4), (485,5,4), (102,2,4), (534,4,5), (486,5,4), (309,0,5), (104,2,4), (536,4,5), (105,2,4), (489,3,4), (314,0,5), (106,2,4), (492,3,4), (492,5,4), (109,2,4), (110,2,4), (494,3,4), (542,4,5), (112,2,5), (113,2,5), (545,4,5), (114,2,5), (546,4,5), (115,2,5), (117,2,5), (502,3,5), (124,2,5), (506,5,6), (510,3,5), (562,4,6), (515,3,6), (520,3,6), (336,0,4), (481,1,3), (338,0,4), (480,4,5), (484,1,5), (481,2,3), (529,3,4), (481,4,3), (529,5,4), (489,1,4), (346,0,4), (530,5,5), (492,1,4), (493,1,5), (494,1,4), (484,4,5), (533,3,4), (533,5,4), (486,2,4), (486,4,4), (534,5,5), (535,5,4), (488,2,4), (488,4,4), (489,2,4), (537,3,5), (489,4,4), (507,1,5), (364,0,5), (540,5,5), (493,2,5), (494,2,4), (542,3,5), (494,4,4), (496,2,5), (497,2,5), (497,4,5), (498,2,5), (498,4,5), (499,2,6), (501,2,6), (550,3,5), (505,4,5), (554,5,5), (558,3,6), (514,4,6), (563,3,6), (568,3,7)
]
private def number (a : Symmetry.Index) := a.1.val * 48 + a.2.val
private def decode (n : Nat) : Symmetry.Index := (Fin.ofNat 12 (n / 48), Fin.ofNat 48 (n % 48))
private def entry (a : Symmetry.Index) := parents.getD (number a) (0,0,0)
private def parent (a : Symmetry.Index) := decode (entry a).1
private def gen (a : Symmetry.Index) : Orbit.Generator := Fin.ofNat 6 (entry a).2.1
private def rank (a : Symmetry.Index) := (entry a).2.2

private def validParent (a : Symmetry.Index) : Prop := a = (0,0) ∨
    Symmetry.next (parent a) (gen a) = a ∧ rank (parent a) < rank a

private theorem parent_certificate (a : Symmetry.Index) : validParent a := by
  have check : ∀ r : Symmetry.Rotation, ∀ c : Symmetry.Relabeling, validParent (r,c) := by
    unfold validParent
    decide +kernel
  exact check a.1 a.2

private theorem zero_action (s : State) (hs : bounded s) : Symmetry.act (0,0) s = s := by
  have p : ∀ i : Site, Symmetry.pos (0,0) i = i := by decide +kernel
  have c : ∀ i : Site, Symmetry.col (0,0) i.val = i.val := by decide +kernel
  funext i
  change Symmetry.col (0,0) (s (Symmetry.pos (0,0) i)) = s i
  rw [p]
  exact c ⟨s i, hs i⟩

private theorem generator_bounded (k : Orbit.Generator) (s : State) (hs : bounded s) :
    bounded (Orbit.act k s) := by
  have hc : ∀ (g : Orbit.Generator) (j : Site), Orbit.col g j.val < 60 := by decide +kernel
  exact fun i => hc k ⟨s (Orbit.pos k i), hs _⟩

theorem symmetry_injective (a : Symmetry.Index) (s t : State)
    (hs : bounded s) (ht : bounded t) (eq : Symmetry.act a s = Symmetry.act a t) : s = t := by
  have aux : ∀ n : Nat, ∀ b : Symmetry.Index, rank b = n →
      (∀ u, bounded u → bounded (Symmetry.act b u)) ∧
      (∀ u v, bounded u → bounded v → Symmetry.act b u = Symmetry.act b v → u = v) := by
    intro n
    induction n using Nat.strongRecOn with
    | ind n ih =>
      intro b hb
      rcases parent_certificate b with h | ⟨h, hl⟩
      · subst b
        exact ⟨fun u hu => by rw [zero_action u hu]; exact hu,
          fun u v hu hv e => by rwa [zero_action u hu, zero_action v hv] at e⟩
      · obtain ⟨bound, inj⟩ := ih (rank (parent b)) (hb ▸ hl) (parent b) rfl
        refine ⟨?_, ?_⟩
        · intro u hu
          rw [← h, Symmetry.next_act hu]
          exact generator_bounded _ _ (bound u hu)
        · intro u v hu hv he
          apply inj u v hu hv
          apply generator_injective (gen b) (bound u hu) (bound v hv)
          rwa [← Symmetry.next_act hu, ← Symmetry.next_act hv, h]
  exact (aux (rank a) a rfl).2 s t hs ht eq

-- Native edge coordinates descend through every symmetry and turn.
def edgeAgree (s t : State) : Prop := ∀ i, Projection.edge i → s i = t i

private theorem generator_edge_agree (k : Orbit.Generator) {s t : State}
    (h : edgeAgree s t) : edgeAgree (Orbit.act k s) (Orbit.act k t) := by
  have stable : ∀ (g : Orbit.Generator) (i : Site),
      Projection.edge i → Projection.edge (Orbit.pos g i) := by decide +kernel
  exact fun i hi => congrArg (Orbit.col k) (h _ (stable k i hi))

theorem symmetry_edge_agree (a : Symmetry.Index) {s t : State}
    (hs : bounded s) (ht : bounded t) (h : edgeAgree s t) :
    edgeAgree (Symmetry.act a s) (Symmetry.act a t) := by
  have aux : ∀ n : Nat, ∀ b : Symmetry.Index, rank b = n → ∀ u v,
      bounded u → bounded v → edgeAgree u v →
      edgeAgree (Symmetry.act b u) (Symmetry.act b v) := by
    intro n
    induction n using Nat.strongRecOn with
    | ind n ih =>
      intro b hb u v hu hv huv
      rcases parent_certificate b with e | ⟨e, hl⟩
      · subst b
        rwa [zero_action u hu, zero_action v hv]
      · have prev := ih (rank (parent b)) (hb ▸ hl) (parent b) rfl u v hu hv huv
        rw [← e, Symmetry.next_act hu, Symmetry.next_act hv]
        exact generator_edge_agree _ prev
  exact aux (rank a) a rfl s t hs ht h

theorem step_edge_agree {s t : State} (h : edgeAgree s t) (m : Move) :
    edgeAgree (step s m) (step t m) :=
  fun i hi => h _ ((Projection.stable false m i).1 hi)

theorem bounded_step {s : State} (hs : bounded s) (m : Move) : bounded (step s m) :=
  fun i => hs (src m i)

theorem symmetry_bounded (g : Symmetry.Index) (s : State) (hs : bounded s) :
    bounded (Symmetry.act g s) := by
  have aux : ∀ t, Orbit.From (· = s) t → bounded t := by
    intro t h
    induction h with
    | start he => exact he ▸ hs
    | change k _ ih => exact generator_bounded k _ ih
  exact aux _ (Symmetry.generated hs g)

private theorem parent_decreases (b : Symmetry.Index) (hb : b ≠ (0,0)) :
    rank (parent b) < rank b := by
  rcases parent_certificate b with h | ⟨_, h⟩
  · exact (hb h).elim
  · exact h

-- The native generator move permutations are composed along the checked
-- parent tree. This gives a reproducible move map for every index.
def moveMap (b : Symmetry.Index) (m : Move) : Move :=
  if b = (0,0) then m else Orbit.mv (gen b) (moveMap (parent b) m)
termination_by rank b
decreasing_by exact parent_decreases _ (by assumption)

theorem moveMap_sound (g : Symmetry.Index) (m : Move) (s : State) (hs : bounded s) :
    Symmetry.act g (step s m) = step (Symmetry.act g s) (moveMap g m) := by
  have aux : ∀ n : Nat, ∀ b : Symmetry.Index, rank b = n → ∀ m : Move,
      Symmetry.act b (step s m) = step (Symmetry.act b s) (moveMap b m) := by
    intro n
    induction n using Nat.strongRecOn with
    | ind n ih =>
      intro b hb m
      rcases parent_certificate b with h | ⟨h, hl⟩
      · subst b
        rw [moveMap, if_pos rfl, zero_action _ (bounded_step hs m), zero_action s hs]
      · have hn : b ≠ (0,0) := by
          intro e
          subst b
          have : ¬ rank (parent (0,0)) < rank (0,0) := by decide +kernel
          exact this hl
        have h₁ : Symmetry.act b (step s m) =
            Orbit.act (gen b) (Symmetry.act (parent b) (step s m)) :=
          (congrArg (fun a => Symmetry.act a (step s m)) h.symm).trans
            (Symmetry.next_act (bounded_step hs m) _ _)
        have h₂ : Symmetry.act b s = Orbit.act (gen b) (Symmetry.act (parent b) s) :=
          (congrArg (fun a => Symmetry.act a s) h.symm).trans (Symmetry.next_act hs _ _)
        have h₃ : moveMap b m = Orbit.mv (gen b) (moveMap (parent b) m) := by
          rw [moveMap, if_neg hn]
        rw [h₁, ih (rank (parent b)) (hb ▸ hl) (parent b) rfl m, h₂, h₃]
        exact Orbit.equiv (gen b) (Symmetry.act (parent b) s) [moveMap (parent b) m]
  exact aux (rank g) g rfl m

theorem symmetry_move (g : Symmetry.Index) (m : Move) : ∃ m' : Move,
    ∀ s, bounded s → Symmetry.act g (step s m) = step (Symmetry.act g s) m' :=
  ⟨moveMap g m, fun s hs => moveMap_sound g m s hs⟩

theorem moveMap_surjective (g : Symmetry.Index) (m : Move) : ∃ k, moveMap g k = m := by
  have mv_surj : ∀ (a : Orbit.Generator) (x : Move), ∃ y, Orbit.mv a y = x := by
    decide +kernel
  have aux : ∀ n : Nat, ∀ b : Symmetry.Index, rank b = n → ∀ x : Move, ∃ y, moveMap b y = x := by
    intro n
    induction n using Nat.strongRecOn with
    | ind n ih =>
      intro b hb x
      by_cases h : b = (0,0)
      · subst b
        exact ⟨x, by rw [moveMap, if_pos rfl]⟩
      · obtain ⟨z, hz⟩ := mv_surj (gen b) x
        obtain ⟨y, hy⟩ := ih (rank (parent b)) (hb ▸ parent_decreases b h) (parent b) rfl z
        refine ⟨y, ?_⟩
        rw [moveMap, if_neg h, hy, hz]
  exact aux (rank g) g rfl m

theorem moveMap_injective (g : Symmetry.Index) : Function.Injective (moveMap g) := by
  have mv_inj : ∀ (a : Orbit.Generator) (x y : Move), Orbit.mv a x = Orbit.mv a y → x = y := by
    decide +kernel
  have aux : ∀ n : Nat, ∀ b : Symmetry.Index, rank b = n → Function.Injective (moveMap b) := by
    intro n
    induction n using Nat.strongRecOn with
    | ind n ih =>
      intro b hb x y he
      by_cases h : b = (0,0)
      · subst b
        have hx : moveMap (0,0) x = x := by rw [moveMap, if_pos rfl]
        have hy : moveMap (0,0) y = y := by rw [moveMap, if_pos rfl]
        exact hx.symm.trans (he.trans hy)
      · have hx : moveMap b x = Orbit.mv (gen b) (moveMap (parent b) x) := by
          rw [moveMap, if_neg h]
        have hy : moveMap b y = Orbit.mv (gen b) (moveMap (parent b) y) := by
          rw [moveMap, if_neg h]
        rw [hx, hy] at he
        exact ih _ (hb ▸ parent_decreases b h) (parent b) rfl (mv_inj _ _ _ he)
  exact aux (rank g) g rfl

theorem moveMap_word (g : Symmetry.Index) (w : List Move) (s : State) (hs : bounded s) :
    Symmetry.act g (run s w) = run (Symmetry.act g s) (w.map (moveMap g)) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change Symmetry.act g (run (step s m) w) =
      run (step (Symmetry.act g s) (moveMap g m)) (w.map (moveMap g))
    rw [ih _ (bounded_step hs m), moveMap_sound g m s hs]

theorem symmetry_word (g : Symmetry.Index) (w : List Move) : ∃ w' : List Move,
    w'.length = w.length ∧ ∀ s, bounded s →
      Symmetry.act g (run s w) = run (Symmetry.act g s) w' :=
  ⟨w.map (moveMap g), List.length_map _, fun s hs => moveMap_word g w s hs⟩

theorem within_step {s : State} {n : Nat} (hs : within s n) (m : Move) :
    within (step s m) (n+1) := by
  obtain ⟨w, hw, hg⟩ := hs
  refine ⟨inverse m :: w, ?_, ?_⟩
  · simp only [List.length_cons]; omega
  · change goal (run (step (step s m) (inverse m)) w)
    rw [undo_step]
    exact hg

private theorem map_nd {α β : Type} (xs : List α) (f : α → β) (nd : xs.Nodup)
    (inj : ∀ x ∈ xs, ∀ y ∈ xs, f x = f y → x = y) : (xs.map f).Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨hn, hd⟩ := List.nodup_cons.mp nd
    apply List.nodup_cons.mpr
    constructor
    · intro h
      obtain ⟨y, hy, he⟩ := List.mem_map.mp h
      exact hn ((inj y (by simp [hy]) x (by simp) he) ▸ hy)
    · apply ih hd
      intro y hy z hz
      exact inj y (by simp [hy]) z (by simp [hz])

variable {E V : Type}

structure Geometry (E V : Type) where
  edge : State → E
  vertex : E → V
  nextEdge : E → Move → E
  edge_step : ∀ s m, edge (step s m) = nextEdge (edge s) m
  -- The same index must work for every state on this physical row.
  align : ∀ e r, vertex e = vertex r → ∃ g : Symmetry.Index,
    ∀ s, legal s → edge s = e → edge (Symmetry.act g s) = r

namespace Geometry
variable (d : Geometry E V)

def row (e : E) (n k : Nat) : Prop := ∃ xs : List State, xs.Nodup ∧ k ≤ xs.length ∧
  ∀ s ∈ xs, legal s ∧ within s n ∧ d.edge s = e

def atVertex (v : V) (n k : Nat) : Prop := ∃ e, d.vertex e = v ∧ d.row e n k

def adjacent (v w : V) : Prop := ∃ r m, d.vertex r = v ∧ d.vertex (d.nextEdge r m) = w

-- Transport without spending a turn. This puts the entire witness on the
-- chosen physical representative before its stabilizer is used for pricing.
theorem row_align {e r : E} {n k : Nat} (same : d.vertex e = d.vertex r)
    (h : d.row e n k) : d.row r n k := by
  obtain ⟨xs, nd, size, good⟩ := h
  obtain ⟨g, hg⟩ := d.align e r same
  let f := Symmetry.act g
  refine ⟨xs.map f, map_nd xs f nd ?_, ?_, ?_⟩
  · intro s hs t ht he
    exact symmetry_injective g s t (Symmetry.legal_labels (good s hs).1)
      (Symmetry.legal_labels (good t ht).1) he
  · simpa only [List.length_map] using size
  · intro u hu
    obtain ⟨s, hs, he⟩ := List.mem_map.mp hu
    subst u
    obtain ⟨hl, hw, hr⟩ := good s hs
    exact ⟨legal_symmetry hl g, Symmetry.expand (Symmetry.legal_labels hl) hw g,
      hg s hl hr⟩

theorem at_representative {v : V} {r : E} {n k : Nat} (hr : d.vertex r = v)
    (h : d.atVertex v n k) : d.row r n k := by
  obtain ⟨e, he, hrow⟩ := h
  exact d.row_align (he.trans hr.symm) hrow

theorem propagate {e r : E} {n k : Nat} (m : Move)
    (same : d.vertex e = d.vertex r) (h : d.row e n k) :
    d.row (d.nextEdge r m) (n+1) k := by
  obtain ⟨xs, nd, size, good⟩ := h
  obtain ⟨g, hg⟩ := d.align e r same
  let f := fun s => step (Symmetry.act g s) m
  refine ⟨xs.map f, map_nd xs f nd ?_, ?_, ?_⟩
  · intro s hs t ht he
    have eq : Symmetry.act g s = Symmetry.act g t := by
      have := congrArg (fun u => step u (inverse m)) he
      simpa only [f, undo_step] using this
    exact symmetry_injective g s t (Symmetry.legal_labels (good s hs).1)
      (Symmetry.legal_labels (good t ht).1) eq
  · simpa only [List.length_map] using size
  · intro u hu
    obtain ⟨s, hs, he⟩ := List.mem_map.mp hu
    subst u
    obtain ⟨hb, hw, he⟩ := good s hs
    refine ⟨legal_run (legal_symmetry hb g) [m],
      within_step (Symmetry.expand (Symmetry.legal_labels hb) hw g) m, ?_⟩
    change d.edge (step (Symmetry.act g s) m) = _
    rw [d.edge_step, hg s hb he]

theorem advance {v w : V} {n k : Nat} (h : d.atVertex v n k)
    (edge : d.adjacent v w) : d.atVertex w (n+1) k := by
  obtain ⟨e, he, hr⟩ := h
  obtain ⟨r, m, hr', hw⟩ := edge
  exact ⟨_, hw, d.propagate m (he.trans hr'.symm) hr⟩

theorem stay {v : V} {n k : Nat} (h : d.atVertex v n k) : d.atVertex v (n+1) k := by
  obtain ⟨e, he, xs, nd, size, good⟩ := h
  refine ⟨e, he, xs, nd, size, ?_⟩
  intro s hs
  obtain ⟨hb, hw, hk⟩ := good s hs
  exact ⟨hb, weaken hw (by omega), hk⟩

-- Taking a maximum selects one whole witness. It never combines the
-- populations of incompatible physical rows.
theorem choose_max {v : V} {n a b : Nat} (ha : d.atVertex v n a)
    (hb : d.atVertex v n b) : d.atVertex v n (max a b) := by
  rcases Nat.le_total a b with h | h
  · simpa only [Nat.max_eq_right h] using hb
  · simpa only [Nat.max_eq_left h] using ha

theorem finite_max {v : V} {n initial : Nat} (xs : List Nat)
    (base : d.atVertex v n initial) (each : ∀ k ∈ xs, d.atVertex v n k) :
    d.atVertex v n (xs.foldr max initial) := by
  induction xs with
  | nil => exact base
  | cons k ks ih =>
    exact d.choose_max (each k (by simp)) (ih (fun j hj => each j (by simp [hj])))

theorem relax {v : V} {n initial : Nat} (candidates : List (V × Nat))
    (base : d.atVertex v n initial)
    (incoming : ∀ p ∈ candidates, d.atVertex p.1 n p.2 ∧ d.adjacent p.1 v) :
    d.atVertex v (n+1) ((candidates.map Prod.snd).foldr max initial) := by
  apply d.finite_max _ (d.stay base)
  intro k hk
  obtain ⟨p, hp, rfl⟩ := List.mem_map.mp hk
  exact d.advance (incoming p hp).1 (incoming p hp).2

inductive Walk : V → V → Nat → Prop
  | refl (v) : Walk v v 0
  | next {u v w : V} {q : Nat} : Walk u v q → d.adjacent v w → Walk u w (q+1)

theorem walk {u v : V} {n k q : Nat} (h : d.atVertex u n k) (path : d.Walk u v q) :
    d.atVertex v (n+q) k := by
  induction path with
  | refl => simpa using h
  | next path edge ih => simpa only [Nat.add_succ] using d.advance ih edge

end Geometry

private theorem reach_bounded {s t : State} (hs : bounded s)
    (h : Orbit.From (· = s) t) : bounded t := by
  induction h with
  | start he => exact he ▸ hs
  | change k _ ih => exact generator_bounded k _ ih

private theorem reach_trans {s t u : State} (h : Orbit.From (· = s) t)
    (k : Orbit.From (· = t) u) : Orbit.From (· = s) u := by
  induction k with
  | start he => exact he ▸ h
  | change k _ ih => exact .change k ih

private theorem reach_back (k : Orbit.Generator) (s : State) (hs : bounded s) :
    Orbit.From (· = Orbit.act k s) s := by
  have h : Orbit.From (· = Orbit.act k s) (Orbit.act k (Orbit.act k s)) :=
    .change k (.start rfl)
  by_cases hk : k.val = 0 ∨ k.val = 2
  · have h' := Orbit.From.change k h
    have eq : Orbit.act k (Orbit.act k (Orbit.act k s)) = s := by
      simpa only [reverseGen, if_pos hk] using generator_cancel k s hs
    simpa only [eq] using h'
  · have eq : Orbit.act k (Orbit.act k s) = s := by
      simpa only [reverseGen, if_neg hk] using generator_cancel k s hs
    simpa only [eq] using h

private theorem reach_symm {s t : State} (hs : bounded s) (h : Orbit.From (· = s) t) :
    Orbit.From (· = t) s := by
  induction h with
  | start he => exact he ▸ .start rfl
  | change k h ih => exact reach_trans (reach_back k _ (reach_bounded hs h)) ih

namespace NativeEdge
open Physical.ProductGraph

abbrev Edge := Fin 12 → Nat

def read (s : State) : Edge := fun i => s (EdgeSites.site i)

theorem agree_iff {s t : State} : edgeAgree s t ↔ read s = read t := by
  constructor
  · intro h
    funext i
    exact h _ (EdgeSites.isEdge i)
  · intro h i hi
    obtain ⟨j, hj⟩ := EdgeSites.cover i hi
    subst i
    exact congrFun h j

noncomputable def lift (e : Edge) : State := fun j =>
  if h : ∃ i, EdgeSites.site i = j then e (Classical.choose h) else 0

theorem read_lift (e : Edge) : read (lift e) = e := by
  classical
  funext i
  unfold read lift
  split <;> rename_i h
  · rw [EdgeSites.injective _ _ (Classical.choose_spec h)]
  · exact False.elim (h ⟨i, rfl⟩)

theorem lift_bounded (e : Edge) (h : ∀ i, e i < 60) : bounded (lift e) := by
  classical
  intro j
  unfold lift
  split <;> rename_i he
  · exact h _
  · decide

noncomputable def image (g : Symmetry.Index) (e : Edge) : Edge :=
  read (Symmetry.act g (lift e))

noncomputable def vertex (e : Edge) : Edge → Prop := fun r =>
  if ∀ i, e i < 60 then ∃ g, image g e = r else r = e

private theorem self (e : Edge) : vertex e e := by
  classical
  unfold vertex
  split <;> rename_i h
  · exact ⟨(0,0), by unfold image; rw [zero_action _ (lift_bounded e h), read_lift]⟩
  · rfl

theorem vertex_read (s : State) (hs : bounded s) (r : Edge) :
    vertex (read s) r ↔ ∃ t, Orbit.From (· = s) t ∧ read t = r := by
  classical
  have he : ∀ i, read s i < 60 := fun i => hs _
  simp only [vertex, he, implies_true, ite_true]
  constructor
  · rintro ⟨g, hg⟩
    refine ⟨_, Symmetry.generated hs g, ?_⟩
    have ha : edgeAgree (lift (read s)) s := agree_iff.mpr (read_lift _)
    have hb := symmetry_edge_agree g (lift_bounded _ he) hs ha
    exact (agree_iff.mp hb).symm.trans hg
  · rintro ⟨t, ht, hr⟩
    obtain ⟨g, hg⟩ := (Symmetry.orbit_iff hs).mp ht
    refine ⟨g, ?_⟩
    have ha : edgeAgree (lift (read s)) s := agree_iff.mpr (read_lift _)
    have hb := symmetry_edge_agree g (lift_bounded _ he) hs ha
    exact (agree_iff.mp hb).trans ((congrArg read hg).trans hr)

theorem vertex_reachable {s t : State} (hs : bounded s) (h : Orbit.From (· = s) t) :
    vertex (read s) = vertex (read t) := by
  have ht := reach_bounded hs h
  have back := reach_symm hs h
  funext r
  apply propext
  rw [vertex_read s hs, vertex_read t ht]
  constructor
  · rintro ⟨u, hu, hr⟩
    exact ⟨u, reach_trans back hu, hr⟩
  · rintro ⟨u, hu, hr⟩
    exact ⟨u, reach_trans h hu, hr⟩

theorem vertex_image (s : State) (hs : bounded s) (g : Symmetry.Index) :
    vertex (read s) = vertex (read (Symmetry.act g s)) :=
  vertex_reachable hs (Symmetry.generated hs g)

theorem vertex_of_image (e : Edge) (he : ∀ i, e i < 60) (g : Symmetry.Index) :
    vertex e = vertex (image g e) := by
  have h := vertex_image (lift e) (lift_bounded e he) g
  simpa only [read_lift, image] using h

noncomputable def next (e : Edge) (m : Move) : Edge := read (step (lift e) m)

theorem next_read (s : State) (m : Move) : read (step s m) = next (read s) m := by
  apply agree_iff.mp
  apply step_edge_agree
  apply agree_iff.mpr
  exact (read_lift (read s)).symm

-- Equality of vertex predicates gives a single native index carrying
-- every legal state of the physical source row to the destination row.
theorem align (e r : Edge) (h : vertex e = vertex r) : ∃ g : Symmetry.Index,
    ∀ s, legal s → read s = e → read (Symmetry.act g s) = r := by
  classical
  have hr : vertex e r := h ▸ self r
  by_cases he : ∀ i, e i < 60
  · have hx : ∃ g, image g e = r := by simpa [vertex, he] using hr
    obtain ⟨g, hg⟩ := hx
    refine ⟨g, ?_⟩
    intro s hs heq
    have ha : edgeAgree s (lift e) := agree_iff.mpr (heq.trans (read_lift e).symm)
    have hb := symmetry_edge_agree g (Symmetry.legal_labels hs) (lift_bounded e he) ha
    exact (agree_iff.mp hb).trans hg
  · have hre : r = e := by simpa [vertex, he] using hr
    subst r
    exact ⟨(0,0), fun s hs heq => by rw [zero_action s (Symmetry.legal_labels hs), heq]⟩

theorem next_bounded (e : Edge) (he : ∀ i, e i < 60) (m : Move) :
    ∀ i, next e m i < 60 := fun i => bounded_step (lift_bounded e he) m _

theorem arc_of_image (e r : Edge) (he : ∀ i, e i < 60) (m : Move)
    (g : Symmetry.Index) (hg : image g (next e m) = r) :
    vertex (next e m) = vertex r := by
  rw [vertex_of_image _ (next_bounded e he m) g, hg]

noncomputable def geometry : Geometry Edge (Edge → Prop) where
  edge := read
  vertex := vertex
  nextEdge := next
  edge_step := next_read
  align := align

end NativeEdge

-- A time-indexed version of relaxation. At each depth a fresh offer
-- can enter at that depth's budget, or a whole row can be advanced one turn.
def score (offer : Nat → V → Nat) (preds : V → List V) : Nat → V → Nat
  | 0, v => offer 0 v
  | n+1, v => max (offer (n+1) v)
      (((preds v).map (score offer preds n)).foldr max (score offer preds n v))

namespace Geometry
variable (d : Geometry E V)

theorem score_sound (offer : Nat → V → Nat) (preds : V → List V) (base : Nat)
    (incoming : ∀ v u, u ∈ preds v → d.adjacent u v)
    (offers : ∀ n v, d.atVertex v (base+n) (offer n v)) (n : Nat) (v : V) :
    d.atVertex v (base+n) (score offer preds n v) := by
  induction n generalizing v with
  | zero => simpa only [score, Nat.add_zero] using offers 0 v
  | succ n ih =>
    have stay : d.atVertex v (base+n+1) (score offer preds n v) := d.stay (ih v)
    have each : ∀ k ∈ (preds v).map (score offer preds n), d.atVertex v (base+n+1) k := by
      intro k hk
      obtain ⟨u, hu, rfl⟩ := List.mem_map.mp hk
      exact d.advance (ih u) (incoming v u hu)
    have propagated := d.finite_max _ stay each
    simpa only [score, Nat.add_succ] using d.choose_max (offers (n+1) v) propagated

-- A finite graph may store only representatives and incoming moves.
-- Each arc certifies alignment of its actual endpoint to the destination.
theorem indexed_advance {i j : E} {n k : Nat} (m : Move)
    (arc : d.vertex (d.nextEdge i m) = d.vertex j) (h : d.row i n k) :
    d.row j (n+1) k := by
  have v : d.atVertex (d.vertex j) (n+1) k :=
    d.advance ⟨i, rfl, h⟩ ⟨i, m, rfl, arc⟩
  exact d.at_representative rfl v

def indexedScore {I : Type} (offer : Nat → I → Nat) (preds : I → List (I × Move)) :
    Nat → I → Nat
  | 0, i => offer 0 i
  | n+1, i => max (offer (n+1) i)
      (((preds i).map (fun p => indexedScore offer preds n p.1)).foldr max
        (indexedScore offer preds n i))

theorem indexed_sound {I : Type} (rep : I → E) (offer : Nat → I → Nat)
    (preds : I → List (I × Move)) (base : Nat)
    (arcs : ∀ i p, p ∈ preds i → d.vertex (d.nextEdge (rep p.1) p.2) = d.vertex (rep i))
    (offers : ∀ n i, d.row (rep i) (base+n) (offer n i)) (n : Nat) (i : I) :
    d.row (rep i) (base+n) (indexedScore offer preds n i) := by
  induction n generalizing i with
  | zero => simpa only [indexedScore, Nat.add_zero] using offers 0 i
  | succ n ih =>
    have stay : d.row (rep i) (base+n+1) (indexedScore offer preds n i) := by
      have h : d.atVertex (d.vertex (rep i)) (base+n) (indexedScore offer preds n i) :=
        ⟨rep i, rfl, ih i⟩
      exact d.at_representative rfl (d.stay h)
    have each : ∀ k ∈ (preds i).map (fun p => indexedScore offer preds n p.1),
        d.atVertex (d.vertex (rep i)) (base+n+1) k := by
      intro k hk
      obtain ⟨p, hp, rfl⟩ := List.mem_map.mp hk
      exact ⟨rep i, rfl, d.indexed_advance p.2 (arcs i p hp) (ih p.1)⟩
    have propagated := d.finite_max _ (show d.atVertex (d.vertex (rep i))
      (base+n+1) (indexedScore offer preds n i) from ⟨rep i, rfl, stay⟩) each
    have combined := d.choose_max (show d.atVertex (d.vertex (rep i)) (base+(n+1))
      (offer (n+1) i) from ⟨rep i, rfl, offers (n+1) i⟩) propagated
    exact d.at_representative rfl (by simpa only [indexedScore, Nat.add_succ] using combined)

end Geometry

-- Pricing uses the final physical row's stabilizer bound. The caller
-- supplies the partition of the witness set into full symmetry classes.
theorem stabilizer_price (physical classes stabilizer : Nat) (positive : 0 < stabilizer)
    (fiber_bound : physical ≤ classes * stabilizer) :
    (physical + stabilizer - 1) / stabilizer ≤ classes := by
  apply (Nat.div_le_iff_le_mul positive).mpr
  omega

private theorem list_capacity {I X : Type} (ids : List I) (f : I → List X)
    (h : Nat) (bound : ∀ i ∈ ids, (f i).length ≤ h) :
    (ids.flatMap f).length ≤ ids.length * h := by
  induction ids with
  | nil => simp
  | cons i ids ih =>
    have hi := bound i (by simp)
    have ht := ih (fun j hj => bound j (by simp [hj]))
    rw [List.flatMap_cons, List.length_append, List.length_cons, Nat.succ_mul]
    omega

/-- Count full-state classes on a physical row. `gs` must enumerate every
    symmetry index. Its filtered length is the edge stabilizer order when
    the enumeration is duplicate-free. Full-state stabilizers may be larger
    than one, so this gives a lower bound, including nonfree cases. -/
theorem row_class_bound {G X E : Type} [DecidableEq E]
    (gs : List G) (all : ∀ g : G, g ∈ gs) (act : G → X → X)
    (edge : X → E) (edgeAct : G → E → E)
    (equiv : ∀ g s, edge (act g s) = edgeAct g (edge s))
    (e : E) (states reps : List X) (nd : states.Nodup)
    (row : ∀ x ∈ states, edge x = e) (repRow : ∀ x ∈ reps, edge x = e)
    (covers : ∀ x ∈ states, ∃ r ∈ reps, ∃ g, act g r = x) :
    states.length ≤ reps.length * (gs.filter (fun g => decide (edgeAct g e = e))).length := by
  let stab := gs.filter (fun g => decide (edgeAct g e = e))
  let images := fun r => stab.map (fun g => act g r)
  have sub : states ⊆ reps.flatMap images := by
    intro x hx
    obtain ⟨r, hr, g, hg⟩ := covers x hx
    have he : edgeAct g e = e := by
      rw [← repRow r hr, ← equiv, hg, row x hx]
      exact (repRow r hr).symm
    apply List.mem_flatMap.mpr
    refine ⟨r, hr, List.mem_map.mpr ⟨g, ?_, hg⟩⟩
    exact List.mem_filter.mpr ⟨all g, decide_eq_true he⟩
  have cap := list_capacity reps images stab.length (by
    intro r hr
    exact Nat.le_of_eq (List.length_map _))
  exact Nat.le_trans (nd.length_le_of_subset sub) cap

#print axioms Geometry.row_align
#print axioms Geometry.at_representative
#print axioms Geometry.propagate
#print axioms legal_symmetry
#print axioms symmetry_injective
#print axioms moveMap_sound
#print axioms moveMap_surjective
#print axioms moveMap_injective
#print axioms moveMap_word
#print axioms symmetry_word
#print axioms symmetry_edge_agree
#print axioms step_edge_agree
#print axioms Geometry.walk
#print axioms Geometry.relax
#print axioms Geometry.score_sound
#print axioms Geometry.indexed_sound
#print axioms NativeEdge.geometry
#print axioms NativeEdge.vertex_image
#print axioms NativeEdge.arc_of_image
#print axioms stabilizer_price
#print axioms row_class_bound
end Fto.Construct23.OrbitMaximum
