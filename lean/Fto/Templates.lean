import Fto.Physical
import Fto.RawOrbit
import Fto.Coverage

namespace Fto.Physical
open Projection Algebra Coverage

def seed (j : Label) := run solved (exampleWord j.val)
def variantState (j : Label) (e : Edge) := variant false (exampleWord j.val) e

def matchesTemplate (j : Label) (e : Edge) (t : State) :=
  sameCentre false (seed j) t ∧ sameEdges (variantState j e) t

def Templates := ∀ j e t, oriented t → matchesTemplate j e t → within t (32 - budget j)

theorem toTemplate {x : State} {b : Side} {j : Label} (hx : legal x)
    (h : canon (b,x) = target j) :
    ∃ t e, Orbit.From (· = x) t ∧ matchesTemplate j e t := by
  obtain ⟨t,hor,hsame⟩ := RawOrbit.lift (sameClass.mp h) hx
  have hs : Same false (seed j) t := hsame.symm
  obtain ⟨hc,d,hd⟩ := hs
  refine ⟨t,encode d,hor,hc,fun q hq => ?_⟩
  obtain ⟨f,i,hp⟩ := Projection.complete false _ ((pullStable false (exampleWord j.val) q).1 hq)
  rw [variantState,variantRead _ _ _ _ _ _ hp.symm,decoded]
  exact ((hd q hq f i).mp (by rw [seed,readPull _,← hp,(cycles _ _ _).2.1])).symm

theorem templates_finish (f : Templates) : Finishes := by
  intro j b x hx h
  obtain ⟨t,e,hor,ht⟩ := toTemplate hx h
  exact RawOrbit.undo hx hor (f j e t ⟨x,hx,hor⟩ ht)

theorem raw32 (h : Entrances) (f : Templates) : upper 32 := reduce32 h (templates_finish f)

def once (f : Face) (a : Trit) : List Move :=
  if a.val = 0 then [] else if a.val = 1 then [faceMove false f] else [inverse (faceMove false f)]

def shortSetup (e : Edge) :=
  once 0 (offset e 0) ++ (once 1 (offset e 1) ++ (once 2 (offset e 2) ++ once 3 (offset e 3)))

set_option maxHeartbeats 5000000

theorem once_eq (s : State) (f : Face) (a : Trit) :
    run s (once f a) = run s (spin false f a) := by
  have h : ∀ f a q, pull (once f a) q = pull (spin false f a) q := by decide +kernel
  funext q
  rw [readPull,readPull,h]

theorem setup_eq (e : Edge) :
    run solved (shortSetup e) = run solved (setup false (offset e)) := by
  simp only [shortSetup,setup,run_append,once_eq]

theorem anchor (j : Label) (e : Edge) : within (variantState j e) 11 := by
  have a : ∀ k : Edge, (shortSetup k).length ≤ 4 := by decide +kernel
  have b : ∀ i : Label, (exampleWord i.val).length ≤ 7 := by decide +kernel
  rw [variantState,variant,run_append,← setup_eq,← run_append]
  apply Cursor.solve
  rw [List.length_append]
  exact Nat.add_le_add (a e) (b j)

theorem anchored (j : Label) (e : Edge) (a : Block) :
    within (run (variantState j e) (turns a)) 22 := HA.oneAnchor _ (anchor j e) a

theorem cornerSites : ∀ j : Site, j.val < 24 →
    ∃ r : Fin 3, r.val < 2 ∧ ∃ i, j = tipSite r i := by decide +kernel

theorem ringSites : ∀ j : Site, edge j ∨ centre false j →
    ∃ r f i, j = ringSite r f i := by decide +kernel

/-- For every attainable corner assignment, some choice of the other twelve
    centres solves in 22 turns, in every one of the 27 × 81 templates. -/
theorem eachCorner (j : Label) (e : Edge) {s : State} (hs : legal s) :
    ∃ t, legal t ∧ matchesTemplate j e t ∧ Fibre.sameCorners t s ∧ within t 22 := by
  obtain ⟨v,rfl⟩ := hs
  let w := setup false (offset e) ++ exampleWord j.val
  obtain ⟨a,_,hp,he⟩ := Cursor.adjust w v 0
  have fixed : ∀ q, edge q ∨ centre false q → variantState j e q = run solved (w ++ turns a) q := by
    intro q hq
    obtain ⟨r,f,i,rfl⟩ := ringSites q hq
    rw [run_append,turns,rings,he,offset_zero,Fin.add_zero]
    rfl
  refine ⟨run solved (w ++ turns a),⟨_,rfl⟩,⟨?_,fun q hq => fixed q (.inl hq)⟩,?_,?_⟩
  · intro q hq
    exact ((variation false (exampleWord j.val) e).1 q hq).trans (fixed q (.inr hq))
  · intro q hq
    obtain ⟨r,hr,i,rfl⟩ := cornerSites q hq
    have hw := Cursor.correct solved (w ++ turns a) i
    have hv := Cursor.correct solved v i
    unfold Cursor.fromSolved at hp
    rw [hp] at hw
    rcases (show r = 0 ∨ r = 1 by omega) with rfl|rfl
    · exact hw.1.trans hv.1.symm
    · exact hw.2.1.trans hv.2.1.symm
  · rw [run_append]
    exact anchored j e a

end Fto.Physical
