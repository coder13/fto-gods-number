import MiniLibrary

namespace Fto.Construct23.MiniCover
open Fto Fto.Construct23.MiniLibrary
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000000

def pairs : List Site → List (Site × Site)
  | [] => []
  | a::as => as.map (fun b => (a,b)) ++ pairs as

def parts : Nat → List Site → List (List (List Site))
  | 0, _ => [[]]
  | n+1, a::as => (pairs as).flatMap fun (b,c) =>
      (parts n ((as.erase b).erase c)).map fun p => [a,b,c]::p
  | _+1, [] => []

def sites : List Site := [36,37,38,39,40,41,42,43,44,51,52,53]
def same (p : List (List Site)) (a b : Site) : Bool :=
  p.any fun t => t.contains a && t.contains b

def hit (p : List (List Site)) (i : Fin 129) : Bool :=
  let r := rule i
  same p r.a r.a' && same p r.c r.c'

def check (p : List (List Site)) (n : Nat) : Bool := hit p (Fin.ofNat 129 n)

theorem zip_cover {α β : Type} (p : α → β → Bool) (xs : List α) (ys : List β)
    (hl : xs.length = ys.length) (hc : (xs.zip ys).all (fun z => p z.1 z.2) = true) :
    ∀ x ∈ xs, ∃ y, p x y = true := by
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    cases ys with
    | nil => simp at hl
    | cons y ys =>
      simp only [List.length_cons, Nat.succ.injEq] at hl
      simp only [List.zip_cons_cons, List.all_cons, Bool.and_eq_true] at hc
      intro a ha
      rcases List.mem_cons.mp ha with h|h
      · subst a; exact ⟨y,hc.1⟩
      · exact ih ys hl hc.2 a h

def rest (q : Site × Site) := ((sites.tail.erase q.1).erase q.2)
def pairAt (j : Fin 55) := (pairs sites.tail)[j.val]!
def slice (q : Site × Site) : Prop := ∀ p ∈ parts 3 (rest q),
  ∃ i : Fin 129, hit ([36,q.1,q.2]::p) i = true

theorem cert_slice (q : Site × Site) (ns : List Nat)
    (hl : (parts 3 (rest q)).length = ns.length)
    (hc : (((parts 3 (rest q)).zip ns).all
      (fun z => check ([36,q.1,q.2]::z.1) z.2)) = true) : slice q := by
  intro p hp
  obtain ⟨n,hn⟩ := zip_cover (fun p n => check ([36,q.1,q.2]::p) n) _ _ hl hc p hp
  exact ⟨Fin.ofNat 129 n,hn⟩
end Fto.Construct23.MiniCover
