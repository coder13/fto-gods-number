import Fto.Trapezoid

/- Sticker coordinates follow upper/check-symmetric.cjs. Faces and colours are
   U R F L B BL D BR (0..7). Move 0..7 turns clockwise, 8..15 anticlockwise.
   The nine stickers per face are in triangular reading order.
   upper/sticker_bridge.py independently generates the geometric permutations
   and rotations. All correspondence statements below are kernel checked. -/
namespace Fto.StickerBridge

abbrev Sticker := Fin 72
abbrev Pattern := Sticker → Nat

def stickerRow : Nat → Nat
  | 0 => 0x474645442d4241403f3e3d3c3b3a393837363534333231302f2e1a2c2b2a292321221e1f090e0a20110f1d1c1b431918171615141312241025260d0c0b2728040203070001050608
  | 1 => 0x4746454408060703043e3d3c3b24393837363534333231302f2e2d2c2b2a2928272625233a2221201f1e1d1c1b3f19404116151442430d0b0c10090a0e0f11121713051a18020100
  | 2 => 0x4746454443424140083e3d3c3b110f100c0d353433323f302f2e2d2c2b2a292827262524362237381f1e1d393a16141519121317181a1b201c0e23210b0a09310706050403020100
  | 3 => 0x47464544434241403f3e3d3c3b3a39383711353433321a181915162c2b2a2936272625241f1d1e221b1c20212300050117080614131228100f0e0d0c0b0a092d072e2f0403023031
  | 4 => 0x2d322e44353341403f1f3d3c3b3a393837360034010231302f03042826272b2425292a2c23222120091e1d1c1b1a191817161514131211100f0e0d0c0b0a3e080706054745464243
  | 5 => 0x16464544434241403f1b3d1c1d3a39381e1f312f30342d2e323335363b37293e3c262524232221202c2a2b27281a191817001514131211100f0e0d0c0b0a09080706050403020147
  | 6 => 0x1246131443424115163a38393d36373b3c3e3f44403247452f2e2d0d2b2a292827262524232221201f1e1d1c2c1a191817353334303111100f0e1b0c0b0a09080706050403020100
  | 7 => 0x434142463f404445472429253b2c2a3837360434333231302f2e2d092b0a0b2827260c0d232221201f1e1d1c1b1a191817161514133511100f0e3e3c3d393a080706051203020100
  | 8 => 0x474645441a4241403f3e3d3c3b3a393837363534333231302f2e432c2b2a29090a0e0f112826272024251d1c1b2d19181716151413121f101e220d0c0b2123000501020806070304
  | 9 => 0x47464544121317181a3e3d3c3b23393837363534333231302f2e2d2c2b2a29282726253a242221201f1e1d1c1b041903071615140608090e0a0b110f100c0d434142053f40020100
  | 10 => 0x4746454443424140313e3d3c3b1b1c2021233534333208302f2e2d2c2b2a2928272625240d220c101f1e1d0f11121713141a181915163a38390e36370b0a093f0706050403020100
  | 11 => 0x47464544434241403f3e3d3c3b3a393837283534333200010506082c2b2a2911272625241b201c1d2321221e1f312f30172d2e14131236100f0e0d0c0b0a0916071519040302181a
  | 12 => 0x04020344000141403f093d3c3b3a393837364334424631302f4547242925262c2a2b2728232221203e1e1d1c1b1a191817161514131211100f0e0d0c0b0a1f080706052d2e323335
  | 13 => 0x00464544434241403f283d272b3a39382a2c2d322e2f35333430311f1d1e291b1c2625242322212036373b3c3e1a191817471514131211100f0e0d0c0b0a09080706050403020116
  | 14 => 0x314630344342413335363b37383e3c3d393a1614153212132f2e2d1b2b2a292827262524232221201f1e1d1c0d1a1918173f4044454711100f0e2c0c0b0a09080706050403020100
  | 15 => 0x3f44404147454642430d0b0c3b090a3837361234333231302f2e2d3a2b393d2827263c3e232221201f1e1d1c1b1a191817161514130411100f0e2425292a2c080706053503020100
  | _ => 0
def orientation : Nat → Nat
  | 0 => 0x0706050403020100
  | 1 => 0x0003020106050407
  | 2 => 0x0504070601000302
  | 3 => 0x0201000304070605
  | 4 => 0x0506020301070400
  | 5 => 0x0001070406020305
  | 6 => 0x0203050604000107
  | 7 => 0x0704000103050602
  | 8 => 0x0206070104050300
  | 9 => 0x0004050306070102
  | 10 => 0x0701020603000405
  | 11 => 0x0503000401020607
  | 12 => 0x0605040700030201
  | 13 => 0x0407060502010003
  | 14 => 0x0302010007060504
  | 15 => 0x0100030205040706
  | 16 => 0x0405030002060701
  | 17 => 0x0607010200040503
  | 18 => 0x0102060705030004
  | 19 => 0x0300040507010206
  | 20 => 0x0305060207040001
  | 21 => 0x0107040005060203
  | 22 => 0x0602030500010704
  | 23 => 0x0400010702030506
  | _ => 0
def translation : Nat := 0x010b050f0e000c0209030d070608040a
def reverseMap : Nat := 0x0c0b05090e00070204030d0106080f0a
def leftSite : Nat := 0x27252a1e1c212e30330c0a0f39373c010306404245131518142f410244323446170519070d3f3a1228001f2d311b1636042443092c353e472308111a
def rightSite : Nat := 0x27252a1e1c212e30330c0a0f39373c010306404245131518381d0b263d2b3b291022200e0d3f3a1228001f2d311b1636042443092c353e472308111a
def category : Nat := 0x020202020202020202020202020202020202020202020202010101010101010101010101000000000000000000000000000000000000000000000000
def nativeColours : Nat := 0x0103050706000402
def edgeCodes : Nat := 0xff1fff1cffff21ffffffffffffffffffff1dff1e22ffffffffffffffffffffffffffffffffffffffff23ffff19ff1bffffffffffffffffffffffff201aff18ff
def siteOf : Nat := 0x041c271f0928212916051f2d1d152f232e0c061d331e0f34223510071e391c133b203a0a031a3619113822370e0019241b0d25232614011b3018173221310802182a1a0b2b202c12
def sideOf : Nat := 0x000000000000000000000100010000010000000000000000000000000100010000010000000100010000010000000000000000000000000100010000010000000000000000000000
def leftColour : Nat := 0xffffffffffffffffffffffffffffffff0403050106000702020507000705050702000200ffffffffffffffffffffffffffffffff0403050106000702
def rightColour : Nat := 0xffffffffffffffffffffffffffffffff0403050106000702060301040604060401030301ffffffffffffffffffffffffffffffff0403050106000702

def byte (row i : Nat) := (row >>> (8*i)) % 256
def translate (m : Move) := Fin.ofNat 16 (byte translation m.val)
def backwards (m : Move) := Fin.ofNat 16 (byte reverseMap m.val)
def pull (m : Move) (j : Sticker) := Fin.ofNat 72 (byte (stickerRow m.val) j.val)
def turn (s : Pattern) (m : Move) : Pattern := fun j => s (pull m j)
def play (s : Pattern) (w : List Move) := w.foldl turn s
def start : Pattern := fun j => j.val / 9
def rotated (r : Fin 12) : Pattern := fun j => byte (orientation r.val) (j.val / 9)
def frame (r : Fin 12) : State := fun i => solved (Fin.ofNat 60 (readSite (frameRow r.val) i))
def left (i : Site) := Fin.ofNat 72 (byte leftSite i.val)
def right (i : Site) := Fin.ofNat 72 (byte rightSite i.val)
def kind (i : Site) := byte category i.val
def owner (j : Sticker) := Fin.ofNat 60 (byte siteOf j.val)
def side (j : Sticker) := byte sideOf j.val

/-- Each edge has one sticker in each checkerboard, ordered A then B. -/
def project (s : Pattern) : State := fun i =>
  if kind i = 1 then byte edgeCodes (8*s (left i) + s (right i))
  else byte nativeColours (s (left i)) + 18 * kind i

def render (s : State) : Pattern := fun j =>
  byte (if side j = 0 then leftColour else rightColour) (s (owner j))

set_option maxHeartbeats 4000000

theorem bijection : ∀ m, translate (backwards m) = m ∧ backwards (translate m) = m :=
  by decide +kernel

private theorem pulls : ∀ m i,
    pull m (left i) = left (src (translate m) i) ∧
    pull m (right i) = right (src (translate m) i) ∧
    kind i = kind (src (translate m) i) := by decide +kernel

private theorem sites : ∀ m j,
    owner (pull m j) = src (translate m) (owner j) ∧
    side (pull m j) = side j := by decide +kernel

theorem project_turn (s : Pattern) (m : Move) :
    project (turn s m) = step (project s) (translate m) := by
  funext i
  obtain ⟨a,b,c⟩ := pulls m i
  simp only [project,turn,step,a,b,c]

theorem render_turn (s : State) (m : Move) :
    render (step s (translate m)) = turn (render s) m := by
  funext j
  obtain ⟨a,b⟩ := sites m j
  simp only [render,turn,step,a,b]

theorem project_play (s : Pattern) (w : List Move) :
    project (play s w) = run (project s) (w.map translate) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change project (play (turn s m) w) = run (step (project s) (translate m)) (w.map translate)
    rw [ih,project_turn]

theorem render_run (s : State) (w : List Move) :
    render (run s w) = play (render s) (w.map backwards) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change render (run (step s m) w) = play (turn (render s) (backwards m)) (w.map backwards)
    rw [ih,← render_turn,(bijection m).1]

theorem project_frame (r : Fin 12) : project (rotated r) = frame r :=
  funext ((by decide +kernel : ∀ k i, project (rotated k) i = frame k i) r)

theorem render_frame (r : Fin 12) : render (frame r) = rotated r :=
  funext ((by decide +kernel : ∀ k j, render (frame k) j = rotated k j) r)

theorem project_start : project start = solved :=
  funext (by decide +kernel : ∀ i, project start i = solved i)

theorem render_solved : render solved = start :=
  funext (by decide +kernel : ∀ j, render solved j = start j)

def checker (c : Nat) : Bool := c == 0 || c == 2 || c == 5 || c == 7
def aligned (s : Pattern) := ∀ j, checker (s j) = checker (start j)

private theorem stable : ∀ m j, checker (start (pull m j)) = checker (start j) :=
  by decide +kernel

theorem aligned_play {s : Pattern} (h : aligned s) (w : List Move) : aligned (play s w) := by
  induction w generalizing s with
  | nil => exact h
  | cons m w ih =>
    exact ih (s := turn s m) (fun j => (h (pull m j)).trans (stable m j))

def pose (k : Fin 24) : Pattern := fun j => byte (orientation k.val) (j.val / 9)

theorem aligned_goal {s : Pattern} (h : aligned s) {k : Fin 24} (hk : s = pose k) :
    ∃ r : Fin 12, s = rotated r := by
  have check : ∀ q : Fin 24, checker (pose q 0) = checker (start 0) → q.val < 12 :=
    by decide +kernel
  subst s
  exact ⟨⟨k.val,check k (h 0)⟩,rfl⟩

def solvable (s : Pattern) (n : Nat) :=
  ∃ w : List Move, w.length ≤ n ∧ ∃ k : Fin 24, play s w = pose k

theorem project_solution {s : Pattern} {n : Nat} (h : aligned s) (hw : solvable s n) :
    within (project s) n := by
  obtain ⟨w,hlen,k,hk⟩ := hw
  obtain ⟨r,hr⟩ := aligned_goal (aligned_play h w) hk
  refine ⟨w.map translate, by simpa using hlen, r, ?_⟩
  rw [← project_play,hr]
  exact project_frame r

theorem render_solution {s : State} {n : Nat} (hw : within s n) :
    solvable (render s) n := by
  obtain ⟨w,hlen,r,hr⟩ := hw
  change run s w = frame r at hr
  refine ⟨w.map backwards, by simpa using hlen, ⟨r.val,by omega⟩, ?_⟩
  rw [← render_run,hr]
  exact render_frame r

/-- Exact equivalence of length bounds on every native framed position. -/
theorem framed_solution (r : Fin 12) (w : List Move) (n : Nat) :
    solvable (render (run (frame r) w)) n ↔ within (run (frame r) w) n := by
  refine ⟨fun h => ?_, render_solution⟩
  rw [render_run,render_frame] at h
  have ha : ∀ k j, checker (rotated k j) = checker (start j) := by decide +kernel
  have h' := project_solution (aligned_play (ha r) _) h
  rw [project_play,project_frame,List.map_map] at h'
  have eq : translate ∘ backwards = id := funext fun m => (bijection m).1
  simpa only [eq,List.map_id] using h'

theorem upper_iff (n : Nat) : upper n ↔ ∀ w, solvable (play start w) n := by
  constructor
  · intro h w
    have hs := render_solution (h _ ⟨w.map translate,rfl⟩)
    rw [render_run,render_solved,List.map_map] at hs
    have eq : backwards ∘ translate = id := funext fun m => (bijection m).2
    simpa only [eq,List.map_id] using hs
  · rintro h _ ⟨w,rfl⟩
    have hs := project_solution (aligned_play (s := start) (fun _ => rfl) _) (h (w.map backwards))
    rw [project_play,project_start,List.map_map] at hs
    have eq : translate ∘ backwards = id := funext fun m => (bijection m).1
    simpa only [eq,List.map_id] using hs

open Projection Physical.Trapezoid

/-- All six A stickers on each native ring occupy one physical A face. -/
theorem ring_faces : ∀ f, ∀ i ∈ hexagon f,
    checker (start (left i)) = true ∧
    start (left i) = start (left (Algebra.ringSite 1 f 0)) ∧ owner (left i) = i :=
  by decide +kernel

theorem face_classes : ∀ m, classA (translate m) = checker (m.val % 8) :=
  by decide +kernel

/-- A sticker is in a moving half exactly when its native site moves. -/
theorem cut : ∀ m i, (pull m (left i) = left i ↔ src (translate m) i = i) :=
  by decide +kernel

def paint (c : Nat) := 36 + byte nativeColours c

private theorem colour_step (s : State) (m : Move) (i : Site)
    (hi : edge i ∨ centre false i) : view (step s m) i = view s (src m i) := by
  have hp := hi.imp (Projection.stable false m i).1 (Projection.stable false m i).2
  simp only [view,ite_eq_left hi,ite_eq_left hp,step]

/-- The native trapezoid test sees the physical A sticker of each edge,
    and the actual centre colour, throughout any framed play. -/
theorem view_agrees (r : Fin 12) (w : List Move) (i : Site)
    (hi : edge i ∨ centre false i) :
    view (run (frame r) w) i = paint (play (rotated r) (w.map backwards) (left i)) := by
  have base : ∀ k j, edge j ∨ centre false j →
      view (frame k) j = paint (rotated k (left j)) := by decide +kernel
  suffices aux : ∀ (s : State) (t : Pattern),
      (∀ j, edge j ∨ centre false j → view s j = paint (t (left j))) →
      view (run s w) i = paint (play t (w.map backwards) (left i)) from
    aux _ _ (base r)
  induction w with
  | nil => exact fun _ _ h => h i hi
  | cons m w ih =>
    intro s t h
    apply ih (step s m) (turn t (backwards m))
    intro j hj
    have hp := hj.imp (Projection.stable false m j).1 (Projection.stable false m j).2
    rw [colour_step s m j hj,h _ hp,turn,(pulls (backwards m) j).1,(bijection m).1]

theorem paint_injective : ∀ a b : Fin 8, paint a.val = paint b.val → a = b :=
  by decide +kernel

theorem project_render_frame_run (r : Fin 12) (w : List Move) :
    project (render (run (frame r) w)) = run (frame r) w := by
  rw [render_run,render_frame,project_play,project_frame,List.map_map]
  have eq : translate ∘ backwards = id := funext fun m => (bijection m).1
  simp only [eq,List.map_id]

/-- The external search is still a premise. Its input is a sticker pattern
    in one of the twelve possible frames. Membership uses exact edge codes
    and A centre colours via the projection, with no corner or B restrictions. -/
def stickerPhaseTwo : Prop := ∀ (r : Fin 12) (w : List Move),
  T0 (project (play (rotated r) w)) → solvable (play (rotated r) w) 23

theorem phase_transfer (h : stickerPhaseTwo) : PhaseTwo := by
  rintro _ ⟨r,w,rfl⟩ ht
  change T0 (run (frame r) w) at ht
  apply (framed_solution r w 23).mp
  rw [render_run,render_frame]
  apply h
  rw [← render_frame,← render_run,project_render_frame_run]
  exact ht

#print axioms phase_transfer
#print axioms view_agrees
#print axioms framed_solution
#print axioms upper_iff
end Fto.StickerBridge
