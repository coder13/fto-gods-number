import Fto.Orbit

/- Native replays of the two examples in §6 of Chaudhary's FTO computation.
   upper/deepest.py translates the pictures and words. Neither the layer
   membership nor the optimality of these solutions is assumed or proved. -/
namespace Fto.Deepest

def target : State := readSite
  0x2b2b272a2a2829292528282a27272b262624252529242426232221201e1f1c1d1a1b1819030004010605070200030506010402070705030106020400
def outside : State := readSite
  0x2b272b2a2a2826292628282a27272b2529242525292424262322211d1e201c1f1a1b1819030004010402070100030506010705030605070206020400

set_option maxHeartbeats 4000000
def a : List Move := [7,10,0,1,2,9,13,0,6,5,6,4,9,12,15,13,7,2,9,8,10,9]
def b : List Move := [2,1,13,9,2,8,14,2,0,5,15,9,5,15,4,1,13,12,15,1,7]
theorem target22 : within target 22 := by
  refine ⟨a,by decide,10,funext ?_⟩
  exact (by decide +kernel : ∀ i, run target a i = Orbit.frame 10 i)
theorem outside21 : within outside 21 := by
  refine ⟨b,by decide,2,funext ?_⟩
  exact (by decide +kernel : ∀ i, run outside b i = Orbit.frame 2 i)

theorem lift {s : State} {w : List Move}
    (h : Orbit.From (· = target) (run s w)) (hw : w.length ≤ 10) : within s 32 := by
  have hp : ∀ t, t = target → within t 22 := by
    rintro _ rfl
    exact target22
  exact prepend (Orbit.expand hp _ h) (by omega)

theorem extra {s : State} {w : List Move}
    (h : Orbit.From (· = outside) (run s w)) (hw : w.length ≤ 11) : within s 32 := by
  have hp : ∀ t, t = outside → within t 21 := by
    rintro _ rfl
    exact outside21
  exact prepend (Orbit.expand hp _ h) (by omega)
end Fto.Deepest
