import RadiusNineCertificate
namespace Fto.Construct23.RadiusNineData
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.RadiusNineCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000000

def r₀ : Fin 12 := 1
def r₁ : Fin 12 := 0
def h₀ : List Move := [12,10,4,5,3,10,14,7,1,3,4,5,6,5]
def h₁ : List Move := [3,9,12,8,13,2,3,14,9,3,12,14,7,13]
def a₀ : State := run (frame r₀) h₀
def a₁ : State := run (frame r₁) h₁

def ca₀ : State := readSite 514169789797970335578511332071167771153986638365729918719570619532379276233646670466943789252702637710601399871752809451461581732422381165741056
theorem ca₀_eq : ca₀ = a₀ := by
  funext j
  exact (by decide +kernel : ∀ i : Site, ca₀ i = a₀ i) j
def ca₁ : State := readSite 489638784426021870152552458790825616458914643294338165146271073384352467720221426075103134249855995103146478282360347473468726174222970559465221
theorem ca₁_eq : ca₁ = a₁ := by
  funext j
  exact (by decide +kernel : ∀ i : Site, ca₁ i = a₁ i) j
def cb0_0 : State := readSite 514169789797970422732119968725685054448016564627964456497011378794729315824720235345977801620294360795303466737003191099786638539692259802153986
theorem cb0_0_eq : cb0_0 = run (frame 1) [12,10,4,5,10,11,4,15,4,10,7,13,7,13] := by
  funext i
  exact (by decide +kernel : ∀ j : Site, cb0_0 j = run (frame 1) [12,10,4,5,10,11,4,15,4,10,7,13,7,13] j) i
def cb0 (_ : List Move) : State := cb0_0
theorem cb0_eq (k : List Move) (hk : k.take 14 ∈ [[12,10,4,5,10,11,4,15,4,10,7,13,7,13]]) : cb0 k = run (frame 1) (k.take 14) := by
  simp only [List.mem_singleton] at hk
  rw [hk]
  exact cb0_0_eq
def cb1_0 : State := readSite 489638784426022086595502934562485626818356040773053705451354401123010963662314849437281669452678664829934131015781134013762781547856492690016001
theorem cb1_0_eq : cb1_0 = run (frame 0) [3,9,12,8,13,2,3,9,4,7,11,6,11,13] := by
  funext i
  exact (by decide +kernel : ∀ j : Site, cb1_0 j = run (frame 0) [3,9,12,8,13,2,3,9,4,7,11,6,11,13] j) i
def cb1_1 : State := readSite 489638784426021913306291275886717897563277193066708611506474496921103472689739310807857630181654864293285768019749975616241527496103523071952641
theorem cb1_1_eq : cb1_1 = run (frame 0) [3,9,12,8,13,2,3,9,6,3,15,4,15,13] := by
  funext i
  exact (by decide +kernel : ∀ j : Site, cb1_1 j = run (frame 0) [3,9,12,8,13,2,3,9,6,3,15,4,15,13] j) i
def cb1 (k : List Move) : State := if k.take 14 = [3,9,12,8,13,2,3,9,4,7,11,6,11,13] then cb1_0 else cb1_1
theorem cb1_eq (k : List Move) (hk : k.take 14 ∈ [[3,9,12,8,13,2,3,9,4,7,11,6,11,13],[3,9,12,8,13,2,3,9,6,3,15,4,15,13]]) : cb1 k = run (frame 0) (k.take 14) := by
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hk
  rcases hk with hk | hk
  · simp only [cb1, hk, ↓reduceIte]; exact cb1_0_eq
  · have hn : k.take 14 ≠ [3,9,12,8,13,2,3,9,4,7,11,6,11,13] := by rw [hk]; decide
    simp only [cb1, if_neg hn, hk]; exact cb1_1_eq

/-- Checking cached physical endpoints is equivalent to checking the full
    words, provided their prefixes are among the certified cached heads. -/
def FastGood (z : Entry) : Prop :=
  (∀ j : Tip, cWord z.x j = Shell.perm z.c j) ∧ eWord z.x = z.e ∧
  z.k₀.length ≤ 23 ∧ z.k₁.length ≤ 23 ∧
  z.k₀.take 14 ∈ [[12,10,4,5,10,11,4,15,4,10,7,13,7,13]] ∧ z.k₁.take 14 ∈ [[3,9,12,8,13,2,3,9,4,7,11,6,11,13],[3,9,12,8,13,2,3,9,6,3,15,4,15,13]] ∧
  (∀ j : Site, run ca₀ (z.x.map bmove) j = run (cb0 z.k₀) (z.k₀.drop 14) j) ∧
  (∀ j : Site, run ca₁ (z.x.map bmove) j = run (cb1 z.k₁) (z.k₁.drop 14) j)

instance (z : Entry) : Decidable (FastGood z) := by
  unfold FastGood
  infer_instance

theorem fast_sound {z : Entry} (hz : FastGood z) : Good a₀ a₁ r₀ r₁ z := by
  obtain ⟨hx,he,hk,hl,hp,hq,h₀,h₁⟩ := hz
  refine ⟨hx,he,hk,hl,?_,?_⟩
  · have h := funext h₀
    rw [ca₀_eq, cb0_eq _ hp, ← run_append, List.take_append_drop] at h
    exact fun j => congrFun h j
  · have h := funext h₁
    rw [ca₁_eq, cb1_eq _ hq, ← run_append, List.take_append_drop] at h
    exact fun j => congrFun h j
end Fto.Construct23.RadiusNineData
