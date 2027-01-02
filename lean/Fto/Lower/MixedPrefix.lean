import Fto.Lower.MixedLift
import Fto.Lower.Normal

/-! An alternative to a verified lifted BFS. For prefixes of at least
three moves, start with one of eighteen pairs of maximal axis blocks and
append arbitrary blocks, changing axis at each boundary. This covers a
representative of every shortest lifted prefix. -/
namespace Fto.Lower.MixedPrefix
open Orbit MixedLift LiftedFrames
set_option maxHeartbeats 60000000
set_option maxRecDepth 8192
abbrev Block := Fin 32
abbrev Gen := Fin 4

-- Produced by python3 -B lower/h200/six_lifted_prefix.py --lean
def block : Block → List Move
  | 0 => [0, 7]
  | 1 => [0, 15]
  | 2 => [0]
  | 3 => [8, 7]
  | 4 => [8, 15]
  | 5 => [8]
  | 6 => [7]
  | 7 => [15]
  | 8 => [1, 6]
  | 9 => [1, 14]
  | 10 => [1]
  | 11 => [9, 6]
  | 12 => [9, 14]
  | 13 => [9]
  | 14 => [6]
  | 15 => [14]
  | 16 => [2, 3]
  | 17 => [2, 11]
  | 18 => [2]
  | 19 => [10, 3]
  | 20 => [10, 11]
  | 21 => [10]
  | 22 => [3]
  | 23 => [11]
  | 24 => [4, 5]
  | 25 => [4, 13]
  | 26 => [4]
  | 27 => [12, 5]
  | 28 => [12, 13]
  | 29 => [12]
  | 30 => [5]
  | _ => [13]
def movesTable : Nat := 0x7b9ac5a928288e409860ffbbcdeb38acaf48da70f7f58cf77cb5e508d67431c400946473d484b56cacaf48da70eebfccfb78398a4188207b9ac5a9286a9ec4b968bdab49ca30398a418820eebfccfb78
def routes : Nat := 0xf21e43c8790f21e43c87901a0340680d01a0340680d04e09c1382704e09c1382700000000000000000000000ca194328650ca19432865012024048090120240480900a0140280500a014028050000000000000000000000020040080100200400801026c4d89b13626c4d89b13604608c1182304608c1182300000000000000000000000200403c8100f21e40801026c4d80680d01a0349b00d04608c1382704e09c118270000000000000000000000020040328100201940806526c4d8049360120240480904608c0282300a01402805000000000000000000000002404809012024048090120100200400801002004008142284508a1142284508a100000000000000000000000240483c8790241e4090120100200680d01a034068081422841382704e09c138a1000000000000000000000002404832812024194328120100200480901002404809142284028051420140280502604c0981302604c09813000000000000000000000008e11c2384708e11c2384709a1342684d09a1342684d0080100200400801002004000000000000000000000008a1142284508a1142284502204408811022044088116cad95b2b656cad95b2b6500000000000000000000001b23646c8d91b23646c8d906c0d81b03606c0d81b0366cad940981302604db2813000000000000000000000008e11c6c8471b23642384709a1341b04d06c0d82684d6cad940236500801002004000000000000000000000008a1146c8d908a364228450220441b0360220d8088110b21642c8590b21642c859000000000000000000000002c0580b01602c0580b01604c0981302604c098130260b21640981302604c09859000000000000000000000008e11c0b04702c0580b01609a1341304d09a098268260b2164020040b201002004000000000000000000000008a1140b04508a0580b04502204413011022098130110700e01c0380700e01c03820a4148290520a41482905000000000000000000000051aa3546a8d51aa3546a8d0500a0140280500a0140280300600c0180300600c018000000000000000000000010a2144288510a214428850720e41c8390720e41c83903c0780f01e03c0780f01e000000000000000000000000600c0180300600c018030720e41c0390700e01c83920a4140f01e03c0788281e000000000000000000000051aa340180300600d468030720e4140390720a01c8280300600f01e03c0780f018000000000000000000000010a2140180300600c0188500200400801002004008010320640c8190320640c819000000000000000000000000400801002004008010020020041c0380020e00080120a4140c9050320640c819000000000000000000000051aa340128d00400801002002004140010020a0140010300600c8190300640c819000000000000000000000010a2140100210a0080100214628c518a314628c518a3082104208410821042084111a2344688d11a2344688d00000000000000000000000420841082104208410821092124248490921242484950aa1542a8550aa1542a85000000000000000000000000e01c0380700e01c038071cc398730e61cc398730e601c0380700e01c0380700e000000000000000000000000e01c5180714628c03807082104730411cc3982084111a2340700e01c0384680e000000000000000000000000e01c1080700e08403821092124730e60923982484950aa140700e01c03807285000000000000000000000004a0941282504a0941282500c0180300600c018030060000000000000000000000000000000000000000000004a094518a304a28c128250821040304100c0180300611a2340008d00000000000000000000000000000000004a0941082504a08410825092124030060920180300650aa140000050a000000000000000000000000000000
def starts : List (Block × Block) := [(0, 8), (0, 9), (0, 10), (0, 12), (0, 13), (1, 8), (1, 9), (1, 10), (1, 11), (1, 13), (2, 8), (2, 9), (2, 10), (2, 11), (2, 12), (2, 13), (2, 14), (2, 15)]

def axis (a : Block) := a.val / 8
def gen (k : Gen) : Generator := Fin.ofNat 6 (k.val+2)
def change (k : Gen) (a : Block) : Block :=
  Fin.ofNat 32 (movesTable >>> (5*(32*k.val+a.val)))
def readRoute : Nat → Nat → List Gen
  | 0, _ => []
  | n+1, x => if x = 0 then [] else Fin.ofNat 4 (x-1) :: readRoute n ((x-1)/4)
def route (a b : Block) : List Gen :=
  readRoute 5 ((routes >>> (11*(32*a.val+b.val))) % 2048)
def send (ks : List Gen) (a : Block) := ks.foldl (fun b k => change k b) a

theorem size : starts.length = 18 := by decide +kernel
theorem covers : ∀ a b, axis a ≠ axis b →
    (send (route a b) a,send (route a b) b) ∈ starts := by decide +kernel

private theorem exchange : ∀ k a i, path (block (change k a)) i =
    lift (gen k) (path (block a)) i := by decide +kernel
private theorem unchanged : ∀ k i, pos (gen k) (left (gen k) i) = i := by decide +kernel
private theorem fixed : ∀ k i, left (gen k) (pos (gen k) i) = i := by decide +kernel
private theorem distinct : ∀ k a b, axis a ≠ axis b → axis (change k a) ≠ axis (change k b) :=
  by decide +kernel
private theorem lengths : ∀ k a, (block (change k a)).length = (block a).length := by decide +kernel

def spell : List Block → List Move
  | [] => []
  | a::w => block a ++ spell w

def off (a : Block) : List Block → Prop
  | [] => True
  | b::w => axis a ≠ axis b ∧ off b w

def ordered : List Block → Prop
  | [] => True
  | a::w => off a w

def Retain (w : List Move) :=
  ∃ a b bs, (a,b) ∈ starts ∧ off b bs ∧ w = spell (a::b::bs)

private theorem concat (u w : List Move) : path (u ++ w) = path u ∘ path w := by
  induction u with
  | nil => rfl
  | cons m u ih => rw [List.cons_append,path,path,ih]; rfl

private theorem mapped (k : Gen) (w : List Block) :
    path (spell (w.map (change k))) = lift (gen k) (path (spell w)) := by
  induction w with
  | nil => exact (funext (fixed k)).symm
  | cons a w ih =>
    rw [List.map_cons,spell,spell,concat,concat,ih,funext (exchange k a)]
    funext i
    simp only [lift,Function.comp_apply,unchanged]

private theorem preserve (k : Gen) (w : List Block) :
    (spell (w.map (change k))).length = (spell w).length ∧
    ∀ a, off a w → off (change k a) (w.map (change k)) := by
  induction w with
  | nil => exact ⟨rfl,fun _ _ => trivial⟩
  | cons b w ih =>
    refine ⟨by simp only [List.map_cons,spell,List.length_append,ih.1,lengths],?_⟩
    intro a h
    rw [off] at h
    exact ⟨distinct k _ _ h.1,ih.2 _ h.2⟩

private theorem applyRoute (ks : List Gen) (a b : Block) (bs : List Block) (h : off b bs) :
    ∃ zs, off (send ks b) zs ∧
      (spell (send ks a :: send ks b :: zs)).length = (spell (a::b::bs)).length ∧
      Image (path (spell (a::b::bs))) (path (spell (send ks a :: send ks b :: zs))) := by
  induction ks generalizing a b bs with
  | nil => exact ⟨bs,h,rfl,.start⟩
  | cons k ks ih =>
    obtain ⟨zs,hz,len,im⟩ := ih (change k a) _ _ ((preserve k bs).2 b h)
    have ch : Image (path (spell (a::b::bs))) (path (spell ((a::b::bs).map (change k)))) := by
      rw [mapped]
      exact .change _ .start
    exact ⟨zs,hz,len.trans (preserve k (a::b::bs)).1,ch.trans im⟩

private theorem single : ∀ m : Move, ∃ a, block a = [m] := by decide +kernel
private theorem head : ∀ b, ∃ m w, block b = m::w := by
  have ne : ∀ b, block b ≠ [] := by decide +kernel
  intro b
  cases h : block b with
  | nil => exact False.elim (ne b h)
  | cons m w => exact ⟨m,w,rfl⟩

private theorem merge : ∀ a b m, block a = [m] → axis a = axis b →
    allow m ((block b).headD 0) = true →
    ∃ c, axis c = axis b ∧ block c = m::block b := by decide +kernel

private theorem decompose (w : List Move) (h : normal w) :
    ∃ bs, ordered bs ∧ spell bs = w := by
  induction w with
  | nil => exact ⟨[],trivial,rfl⟩
  | cons m w ih =>
    obtain ⟨a,ha⟩ := single m
    obtain ⟨bs,hb,rfl⟩ := ih (fun p x y q e => h (m::p) x y q (by rw [e]; rfl))
    cases bs with
    | nil => exact ⟨[a],trivial,by simp [spell,ha]⟩
    | cons b bs =>
      by_cases eq : axis a = axis b
      · obtain ⟨j,u,hu⟩ := head b
        have ok := h [] m j (u ++ spell bs) (by rw [spell,hu]; rfl)
        have ok' : allow m ((block b).headD 0) = true := by rw [hu]; exact ok
        obtain ⟨c,hc,ec⟩ := merge a b m ha eq ok'
        refine ⟨c::bs,?_,by rw [spell,spell,ec]; rfl⟩
        cases bs with
        | nil => trivial
        | cons d ds =>
          simp only [ordered,off,hc] at hb ⊢
          exact hb
      · exact ⟨a::b::bs,⟨eq,hb⟩,by rw [spell,ha]; rfl⟩

theorem representative (w : List Move) (h : normal w) (len : 3 ≤ w.length) :
    ∃ z, Retain z ∧ z.length = w.length ∧ Image (path w) (path z) := by
  obtain ⟨bs,ok,rfl⟩ := decompose w h
  match bs with
  | [] => simp [spell] at len
  | [a] =>
    have le := (by decide +kernel : ∀ a, (block a).length ≤ 2) a
    simp [spell] at len
    omega
  | a::b::bs =>
    simp only [ordered,off] at ok
    obtain ⟨zs,hz,n,e⟩ := applyRoute (route a b) a b bs ok.2
    exact ⟨_,⟨_,_,zs,covers a b ok.1,hz,rfl⟩,n,e⟩

theorem shortestPrefix {s : State} {n : Nat} {a : List Move} (len : 3 ≤ a.length)
    (hs : Labels s s) (tail : within (run s a) n)
    (shortest : ∀ j, j < a.length+n → ¬ within s j) :
    ∃ w t, Retain w ∧ w.length = a.length ∧ Labels s t ∧ within (run t w) n := by
  obtain ⟨v,le,eq,h⟩ := normalize Fin.val a
  have ep : path v = path a := by
    rw [← replay,← replay] at eq
    exact funext fun i => Fin.ext (congrFun eq i)
  have shell := (cut hs tail shortest .start).1
  have ve : v.length = a.length := by
    apply Classical.byContradiction
    intro ne
    exact shell.2 v (by omega) (by rw [ep]; exact .start)
  obtain ⟨w,hw,nw,e⟩ := representative v h (by omega)
  rw [ep] at e
  obtain ⟨t,ht,hit⟩ := (cut hs tail shortest e).2
  rw [replay] at hit
  exact ⟨w,t,hw,nw.trans ve,ht,hit⟩

#print axioms shortestPrefix
end Fto.Lower.MixedPrefix
