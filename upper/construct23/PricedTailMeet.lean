import MultiRunMeet
import PricedScheduleSupply

/-! Exact target-owned recognition with a priced final A segment.
    A conserved score rejects impossible prefixes before a physical join.
    A score match alone is never a solution. -/
namespace Fto.Construct23.PricedTailMeet
open Fto Fto.Algebra Fto.Construct23.AlternatingRecognition
open Fto.Construct23.MultiRunRecognition Fto.Construct23.MultiRunMeet
open Fto.Construct23.ShortRunGenerator Fto.Construct23.BOrbitForest
open Fto.Construct23.VariableCheckerScores8

/-- The residual price depends on the prefix, and the final key can
    depend on the target. The equality is in the full physical frame. -/
theorem keys_tail_iff {s t : State} (_hs : legal s) (bs : List Bool) (k : Nat) :
    keys (bs ++ [false]) s t k ↔
      ∃ (u : State) (d : Nat), keys bs s u d ∧ d ≤ k ∧
        code u = code t ∧
        ∃ z : Key, shortKey (k-d) z ∧ atA u z = t := by
  constructor
  · intro h
    obtain ⟨u,a,b,hab,ha,hb⟩ := (keys_append bs [false] s t k).1 h
    obtain ⟨z,d,n,hz,hd,he⟩ := hb
    change atA u z = t at he
    obtain ⟨w,hw,hc,he'⟩ := hz
    have hz' : shortKey (k-a) z := ⟨w,by omega,hc,he'⟩
    have hcode : code (atA u z) = code u := code_word u _
    exact ⟨u,a,ha,by omega,hcode.symm.trans (congrArg code he),z,hz',he⟩
  · rintro ⟨u,d,hu,hd,hsco,z,hz,he⟩
    apply (keys_append bs [false] s t k).2
    refine ⟨u,d,k-d,by omega,hu,?_⟩
    exact ⟨z,k-d,0,hz,by omega,he⟩

private theorem generate_mono (bs : List Bool) {a b : Nat} (hab : a ≤ b)
    {w : List Move} (hw : w ∈ generate bs a) : w ∈ generate bs b := by
  induction bs generalizing a b w with
  | nil => simpa only [generate] using hw
  | cons c cs ih =>
    obtain ⟨u,hu,huv⟩ := List.mem_flatMap.mp hw
    obtain ⟨v,hv,he⟩ := List.mem_map.mp huv
    have hu' := (mem_sideWords c a u).1 hu
    apply List.mem_flatMap.mpr
    exact ⟨u,(mem_sideWords c b u).2 ⟨by omega,hu'.2⟩,
      List.mem_map.mpr ⟨v,ih (by omega) hv,he⟩⟩

private theorem generate_at_length (bs : List Bool) (k : Nat) (w : List Move)
    (hw : w ∈ generate bs k) (s : State) : words bs s (run s w) w.length := by
  induction bs generalizing k w s with
  | nil =>
    have he : w = [] := by simpa [generate] using hw
    subst w
    rfl
  | cons b bs ih =>
    obtain ⟨u,hu,huw⟩ := List.mem_flatMap.mp hw
    obtain ⟨v,hv,he⟩ := List.mem_map.mp huw
    subst w
    have hs := ((mem_sideWords b k u).1 hu).2
    refine ⟨u,u.length,v.length,hs,Nat.le_refl _,?_,?_⟩
    · simp only [List.length_append, Nat.le_refl]
    · rw [run_append]
      exact ih _ _ hv _

/-- A finite prefix generator followed by an individually priced A key
    recognizes exactly the requested schedule. -/
theorem generated_tail_iff {s t : State} (hs : legal s) (bs : List Bool) (k : Nat) :
    keys (bs ++ [false]) s t k ↔
      ∃ w ∈ generate bs k, ∃ z : Key,
        shortKey (k-w.length) z ∧ code (run s w) = code t ∧ atA (run s w) z = t := by
  constructor
  · intro h
    obtain ⟨u,d,hu,hd,hc,z,hz,he⟩ := (keys_tail_iff hs bs k).1 h
    obtain ⟨w,hw,heq⟩ := generate_complete bs ((keys_iff bs hs d).1 hu)
    have hlen := Fto.Construct23.PricedScheduleSupply.generated_length bs d w hw
    have hz' : shortKey (k-w.length) z := by
      obtain ⟨v,hv,hc',he'⟩ := hz
      exact ⟨v,by omega,hc',he'⟩
    exact ⟨w,generate_mono bs hd hw,z,hz',by rw [heq]; exact hc,
      by rw [heq]; exact he⟩
  · rintro ⟨w,hw,z,hz,hc,he⟩
    have hwlen := Fto.Construct23.PricedScheduleSupply.generated_length bs k w hw
    have hwkey := (keys_iff bs hs w.length).2 (generate_at_length bs k w hw s)
    exact (keys_tail_iff hs bs k).2
      ⟨run s w,w.length,hwkey,hwlen,hc,z,hz,he⟩

#print axioms keys_tail_iff
#print axioms generated_tail_iff
end Fto.Construct23.PricedTailMeet
