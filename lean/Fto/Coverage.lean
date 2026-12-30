import Fto.HA
import Fto.Finish

/- Correctness of the A-block normal form used by the anchor traversal.
   A domain need only be closed under each A turn. The definition of a path
   includes intermediate states, so a shortcut cannot silently leave it. -/
namespace Fto.Coverage
open Algebra
abbrev Word := List Move
abbrev Block := List Shift
def turns (a : Block) := a.map move

def inA (m : Move) : Bool :=
  decide (m.val % 8 ∈ [0,1,2,5])

theorem inA_move : ∀ a, inA (move a) = true := by decide +kernel

theorem classify : ∀ m, inA m = true → ∃ a, move a = m := by decide +kernel

def oppositePair (a : Shift) (b : Move) :=
  b = Finish.opposite (move a) ∨ b = inverse (Finish.opposite (move a))

theorem otherSide {a b} (ho : oppositePair a b) : inA b = false := by
  have h : ∀ z, inA (Finish.opposite (move z)) = false ∧
      inA (inverse (Finish.opposite (move z))) = false := by decide +kernel
  rcases ho with rfl | rfl
  · exact (h a).1
  · exact (h a).2

def Closed (D : State → Prop) := ∀ s, D s → ∀ a, D (step s (move a))
def path (D : State → Prop) : State → Word → Prop
  | s, [] => D s
  | s, m::w => D s ∧ path D (step s m) w

variable {D : State → Prop} {s : State}
theorem starts {w} (h : path D s w) : D s := by
  cases w with
  | nil => exact h
  | cons => exact h.1

theorem split (s : State) (x y : Word) :
    path D s (x ++ y) ↔ path D s x ∧ path D (run s x) y := by
  induction x generalizing s with
  | nil => exact ⟨fun hy => ⟨starts hy, hy⟩, fun h => h.2⟩
  | cons m x ih =>
    change (D s ∧ path D (step s m) (x ++ y)) ↔
      (D s ∧ path D (step s m) x) ∧ path D (run (step s m) x) y
    rw [ih, and_assoc]

theorem blockPath (h : Closed D) (hs : D s) (u : Block) : path D s (turns u) := by
  induction u generalizing s with
  | nil => exact hs
  | cons a u ih => exact ⟨hs, ih (h _ hs a)⟩

def same (u v : Block) := cWord u = cWord v ∧ eWord u = eWord v

/-- Replace any contiguous A-only block by an equivalent spelling. -/
theorem replaceBlock (h : Closed D) {x y : Word} {a v : Block}
    (hp : path D s (x ++ (turns a ++ y))) (he : same a v) :
    path D s (x ++ (turns v ++ y)) ∧
    run s (x ++ (turns v ++ y)) = run s (x ++ (turns a ++ y)) := by
  have eq : run (run s x) (turns a) = run (run s x) (turns v) := sameRun he.1 he.2 _
  rw [split, split _ (turns a)] at hp
  rw [split, split _ (turns v), ← eq, run_append, run_append _ (turns v),
    run_append s x, run_append _ (turns a), eq]
  exact ⟨⟨hp.1,blockPath h (starts hp.2.1) _,eq ▸ hp.2.2⟩,rfl⟩

/-- Commuting a terminal A across its opposite B also preserves the
    intermediate-state constraint, by closure under the inverse A turn. -/
theorem cross (h : Closed D) {x y : Word} {a b} (ho : oppositePair a b)
    (hp : path D s (x ++ move a :: b :: y)) :
    path D s (x ++ b :: move a :: y) ∧
    run s (x ++ b :: move a :: y) = run s (x ++ move a :: b :: y) := by
  have hc : Finish.commute (move a) b := by
    rcases ho with rfl | rfl
    · exact (Finish.opposite_commutes _).1
    · exact (Finish.opposite_commutes _).2
  have eq : step (step (run s x) (move a)) b = step (step (run s x) b) (move a) :=
    funext fun i => congrArg (run s x) (hc i)
  rw [split, path, path, eq] at hp
  have hb := h _ (starts hp.2.2.2) (undo a)
  rw [undo_inverse, undo_step] at hb
  rw [split, path, path, run_append, run_append s x]
  refine ⟨⟨hp.1,hp.2.1,hb,hp.2.2.2⟩, ?_⟩
  exact congrArg (fun t => run t y) eq.symm

-- At fixed length, each adjacent A,B → B,A rewrite lowers early by one.
def early : Word → Nat
  | [] => 0
  | m::w => early w + if inA m then w.length else 0

def code (rank : Move → Nat) : Word → Nat
  | [] => 0
  | m::w => rank m * 16^w.length + code rank w

theorem earlyBlock (u v : Block) (e : u.length = v.length) (y : Word) :
    early (turns u ++ y) = early (turns v ++ y) := by
  induction u generalizing v with
  | nil => have := List.eq_nil_of_length_eq_zero e.symm; subst v; rfl
  | cons a u ih =>
    cases v with
    | nil => simp at e
    | cons b v =>
      simp at e
      change early (move a :: (turns u ++ y)) = early (move b :: (turns v ++ y))
      rw [early,early,ih v e]
      simp [inA_move,turns,e]

theorem earlyPrefix (x : Word) {u v : Word} (he : u.length = v.length) :
    early (x ++ u) + early v = early (x ++ v) + early u := by
  induction x with
  | nil => exact Nat.add_comm _ _
  | cons m x ih =>
    simp only [List.cons_append,early,List.length_append,he]
    omega

theorem codeAppend (rank : Move → Nat) (x y : Word) :
    code rank (x ++ y) = code rank x * 16^y.length + code rank y := by
  induction x with
  | nil => simp [code]
  | cons m x ih => simp [code,ih,Nat.pow_add,Nat.mul_assoc,Nat.add_mul,Nat.add_assoc]

private theorem minimum {P : Word → Prop} (f : Word → Nat) (existsPath : ∃ x, P x) :
    ∃ x, P x ∧ ∀ y, P y → f x ≤ f y := by
  obtain ⟨x,hx⟩ := existsPath
  generalize hn : f x = n
  induction n using Nat.strongRecOn generalizing x with
  | ind n ih =>
    by_cases ht : ∃ y, P y ∧ f y < n
    · obtain ⟨y,hy,lt⟩ := ht
      exact ih _ lt y hy rfl
    · refine ⟨x,hx,fun y hy => ?_⟩
      rw [hn]
      exact Nat.le_of_not_lt fun lt => ht ⟨y,hy,lt⟩

/-- Removing consecutive turns of the same face never introduces
    an intermediate position, so it respects arbitrary path constraints. -/
theorem noRepeat {x y : Word} {m n : Move}
    (hp : path D s (x ++ m :: n :: y)) (h : Finish.sameFace m n) :
    ∃ z : Word, path D s z ∧ run s z = run s (x ++ m :: n :: y) ∧
      z.length < (x ++ m :: n :: y).length := by
  rw [split,path,path] at hp
  have eq : run s (x ++ m :: n :: y) =
      run (step (step (run s x) m) n) y := by rw [run_append]; rfl
  rw [eq]
  rcases h with h | h <;> subst n
  · have ht := undo_step (step (step (run s x) m) m) m
    rw [triple_step] at ht
    rw [← ht] at hp ⊢
    refine ⟨x ++ inverse m :: y,?_,?_,by simp⟩
    · rw [split,path]
      exact ⟨hp.1,hp.2.1,hp.2.2.2⟩
    · rw [run_append]; rfl
  · rw [undo_step] at hp ⊢
    refine ⟨x ++ y,?_,run_append _ _ _,by simp; omega⟩
    rw [split]
    exact ⟨hp.1,hp.2.2.2⟩

/-- Every A block has the first shortest spelling. No shortest spelling
    can finish with the A opposite the next B. -/
structure Normal (rank : Move → Nat) (z : Word) : Prop where
  reduced : ∀ x y m n, z = x ++ m :: n :: y → ¬ Finish.sameFace m n
  first : ∀ x y u v, z = x ++ (turns u ++ y) → same u v →
    u.length ≤ v.length ∧ (u.length = v.length → code rank (turns u) ≤ code rank (turns v))
  noCross : ∀ x y u v a b, z = x ++ (turns u ++ b::y) → oppositePair a b →
    same u (v ++ [a]) → u.length ≠ v.length+1

/-- The target may be a singleton, or an orbit of equivalent targets.
    Minimizing the code over the latter allows a symmetry tie-breaker. -/
theorem normalizeTo (h : Closed D) (rank : Move → Nat) (w : Word) (hp : path D s w)
    (target : State → Prop) (hw : target (run s w)) :
    ∃ z, path D s z ∧ target (run s z) ∧ z.length ≤ w.length ∧ Normal rank z ∧
      ∀ t, path D s t → target (run s t) → t.length = z.length → early t = early z →
        code rank z ≤ code rank t := by
  let P := fun z => path D s z ∧ target (run s z)
  obtain ⟨u,hu,hmin⟩ := minimum (P := P) List.length ⟨w,hp,hw⟩
  obtain ⟨v,⟨hv,lv⟩,emin⟩ := minimum (P := fun t => P t ∧ t.length ≤ u.length) early
    ⟨u,hu,Nat.le_refl _⟩
  obtain ⟨z,⟨hz,lz,ez⟩,cmin⟩ := minimum
    (P := fun t => P t ∧ t.length ≤ u.length ∧ early t ≤ early v) (code rank)
    ⟨v,hv,lv,Nat.le_refl _⟩
  have shortest : ∀ y, P y → z.length ≤ y.length :=
    fun y hy => Nat.le_trans lz (hmin y hy)
  have earliest : ∀ y, P y → y.length = z.length → early z ≤ early y :=
    fun y hy ey => Nat.le_trans ez (emin y ⟨hy,ey.symm ▸ lz⟩)
  have firstCode : ∀ y, P y → y.length = z.length → early y = early z →
      code rank z ≤ code rank y :=
    fun y hy ly ey => cmin y ⟨hy,ly.symm ▸ lz,ey.symm ▸ ez⟩
  refine ⟨z,hz.1,hz.2,shortest w ⟨hp,hw⟩,⟨?_,?_,?_⟩,fun t ht ht' => firstCode t ⟨ht,ht'⟩⟩
  · intro x y m n eq hf
    subst z
    obtain ⟨t,ht,et,lt⟩ := noRepeat hz.1 hf
    exact Nat.not_lt_of_ge (shortest t ⟨ht,et.symm ▸ hz.2⟩) lt
  · intro x y a b hz' he
    subst z
    obtain ⟨hpath,hword⟩ := replaceBlock h hz.1 he
    have py : P (x ++ (turns b ++ y)) := ⟨hpath,hword.symm ▸ hz.2⟩
    constructor
    · simpa [turns] using shortest _ py
    · intro len
      have len' : (turns b ++ y).length = (turns a ++ y).length := by simp [turns,len]
      have ee : early (x ++ (turns b ++ y)) = early (x ++ (turns a ++ y)) := by
        have := earlyPrefix x len'
        rw [earlyBlock b a len.symm] at this
        omega
      have cc := firstCode _ py (by simp [len']) ee
      rw [codeAppend rank x,codeAppend rank x,len',codeAppend rank (turns a),
        codeAppend rank (turns b)] at cc
      apply Nat.le_of_not_lt
      intro hc
      have hlt := Nat.mul_lt_mul_of_pos_right hc (Nat.pow_pos (a := 16) (n := y.length) (by decide))
      omega
  · intro x y a t m b hz' ho he len
    subst z
    obtain ⟨hpath,hword⟩ := replaceBlock h hz.1 he
    have eq : x ++ (turns (t ++ [m]) ++ b::y) =
        (x ++ turns t) ++ move m :: b :: y := by simp [turns]
    rw [eq] at hpath hword
    obtain ⟨hswap,hend⟩ := cross h ho hpath
    have hnew := earliest _ ⟨hswap,(hend.trans hword).symm ▸ hz.2⟩ (by simp [turns,len]; omega)
    have hlen : (turns a ++ b :: y).length = (turns (t ++ [m]) ++ b :: y).length := by
      simp [turns,len]; omega
    have hcost := earlyPrefix x hlen
    rw [earlyBlock a (t ++ [m]) (by simp [len]),eq] at hcost
    have hcross := earlyPrefix (x ++ turns t)
      (show (move m :: b :: y).length = (b :: move m :: y).length from rfl)
    simp only [early,inA_move,otherSide ho,ite_true,Bool.false_eq_true,ite_false,
      List.length_cons] at hcross
    omega

theorem Normal.prefix {rank z} (hn : Normal rank z) {x y : Word}
    (eq : z = x ++ y) : Normal rank x where
  reduced p q m n e := hn.reduced p (q ++ y) m n (by rw [eq,e]; simp)
  first p q u v e he := hn.first p (q ++ y) u v (by rw [eq,e]; simp) he
  noCross p q u v a b e ho he :=
    hn.noCross p (q ++ y) u v a b (by rw [eq,e]; simp) ho he

def EndsAtB (x : Word) : Prop :=
  x = [] ∨ ∃ y b, x = y ++ [b] ∧ inA b = false

theorem factor (w : Word) : ∃ x a, w = x ++ turns a ∧ EndsAtB x := by
  induction w with
  | nil => exact ⟨[],[],rfl,Or.inl rfl⟩
  | cons m w ih =>
    obtain ⟨x,a,e,hx⟩ := ih
    rw [e]
    rcases hx with rfl | ⟨y,b,rfl,hb⟩
    · cases hm : inA m with
      | false => exact ⟨[m],a,rfl,Or.inr ⟨[],m,rfl,hm⟩⟩
      | true =>
        obtain ⟨b,rfl⟩ := classify m hm
        exact ⟨[],b::a,rfl,Or.inl rfl⟩
    · exact ⟨m :: (y ++ [b]),a,rfl,Or.inr ⟨m::y,b,rfl,hb⟩⟩

/-- Searching normal prefixes through the last B turn suffices.
    The unsearched A suffix can always be charged to the remaining budget. -/
theorem anchorPrefix (h : Closed D) (rank : Move → Nat) (w : Word) (hp : path D s w) :
    ∃ x a, path D s x ∧ EndsAtB x ∧ Normal rank x ∧ x.length + a.length ≤ w.length ∧
      run (run s x) (turns a) = run s w := by
  obtain ⟨z,hz,he,hl,hn,_⟩ :=
    normalizeTo h rank w hp (fun t => t = run s w) rfl
  obtain ⟨x,a,e,hb⟩ := factor z
  subst z
  rw [split] at hz
  exact ⟨x,a,hz.1,hb,hn.prefix rfl,by simpa [turns] using hl,by rw [← run_append]; exact he⟩

theorem codeBound {rank : Move → Nat} (hr : ∀ m, rank m < 16) (w : Word) :
    code rank w < 16^w.length := by
  induction w with
  | nil => simp [code]
  | cons m w ih =>
    rw [code,List.length_cons,Nat.pow_succ,Nat.mul_comm (16^w.length)]
    have h := Nat.mul_le_mul_right (16^w.length) (hr m)
    rw [Nat.succ_mul] at h
    omega

theorem earlyRename (f : Move → Move) (hf : ∀ m, inA (f m) = inA m) (w : Word) :
    early (w.map f) = early w := by
  induction w with
  | nil => rfl
  | cons m w ih => simp [early,hf,ih]

/-- If a symmetry preserves the target set and path, the last tie-breaker
    in normalizeTo permits pruning its image at any prefix it fixes. -/
theorem stabilizer {rank : Move → Nat} (hr : ∀ m, rank m < 16)
    {target : State → Prop} {z : Word}
    (hc : ∀ t : Word, path D s t → target (run s t) → t.length = z.length →
      early t = early z → code rank z ≤ code rank t)
    (f : Move → Move) (hf : ∀ m, inA (f m) = inA m)
    (hp : path D s (z.map f)) (ht : target (run s (z.map f)))
    {x y : Word} {m : Move} (eq : z = x ++ m :: y) (fix : x.map f = x) :
    rank m ≤ rank (f m) := by
  have he := hc _ hp ht (List.length_map f) (earlyRename _ hf z)
  rw [eq,List.map_append,fix,List.map_cons,codeAppend,codeAppend rank x,
    List.length_cons,List.length_cons,List.length_map,code,code,List.length_map] at he
  apply Nat.le_of_not_lt
  intro lt
  have le := Nat.mul_le_mul_right (16^y.length) lt
  rw [Nat.succ_mul] at le
  have bound := codeBound hr (y.map f)
  rw [List.length_map] at bound
  omega


/- The B-centre key of the orbit traversal uses the original corner
   stickers as positions. The labels themselves need not be distinct. -/
def cycle3 (a b c i : Tip) : Tip := if i = a then b else if i = b then c else if i = c then a else i

/-- Relative motion of B centres and their adjacent B corner stickers.
    The triples below use the repository's native clockwise convention. -/
def relativeB (m : Move) : Tip → Tip :=
  match m.val with
  | 3 => cycle3 5 9 7
  | 4 => cycle3 2 6 10
  | 6 => cycle3 1 11 3
  | 7 => cycle3 0 4 8
  | 11 => cycle3 5 7 9
  | 12 => cycle3 2 10 6
  | 14 => cycle3 1 3 11
  | 15 => cycle3 0 8 4
  | _ => id

set_option maxHeartbeats 2000000 in
theorem keySource : ∀ m i, src m (tipSite 0 i) = tipSite 0 (corner m i) ∧
    src m (tipSite 1 i) = tipSite 1 (corner m i) ∧
    src m (tipSite 2 i) = tipSite 2 (relativeB m (corner m i)) := by decide +kernel

structure Cursor where
  pull : Tip → Tip
  push : Tip → Tip
  key : Tip → Nat
  left : ∀ i, push (pull i) = i
  right : ∀ i, pull (push i) = i

namespace Cursor

def start (s : State) : Cursor :=
  ⟨id,id,s ∘ tipSite 2,fun _ => rfl,fun _ => rfl⟩

def advance (c : Cursor) (m : Move) : Cursor where
  pull := c.pull ∘ corner m
  push := corner (inverse m) ∘ c.push
  key := c.key ∘ c.pull ∘ relativeB m ∘ c.push
  left i := by simp [Function.comp,c.left,corner_inv']
  right i := by simp [Function.comp,c.right,corner_inv]

theorem fixed (c : Cursor) (m : Shift) : (c.advance (move m)).key = c.key := by
  have h : ∀ a i, relativeB (move a) i = i := by decide +kernel
  funext i
  simp [advance,h,c.right]

/-- Decoding the key gives exactly the B centres after any word.
    The pullback used to decode it also tracks the B corner stickers. -/
theorem correct (s : State) (w : Word) :
    let c := w.foldl advance (start s)
    ∀ i, run s w (tipSite 0 i) = s (tipSite 0 (c.pull i)) ∧
      run s w (tipSite 1 i) = s (tipSite 1 (c.pull i)) ∧
      run s w (tipSite 2 i) = c.key (c.pull i) := by
  rw [← List.reverse_reverse w]
  generalize w.reverse = v
  induction v with
  | nil => exact fun _ => ⟨rfl,rfl,rfl⟩
  | cons m v ih =>
    rw [List.reverse_cons]
    intro c i
    let a := v.reverse.foldl advance (start s)
    have eq : c = a.advance m := by simp [a,c]
    rw [eq,run_append]
    change step (run s v.reverse) m _ = _ ∧ step (run s v.reverse) m _ = _ ∧
      step (run s v.reverse) m _ = _
    rw [step,step,step,(keySource m i).1,(keySource m i).2.1,(keySource m i).2.2]
    refine ⟨(ih _).1,(ih _).2.1, ?_⟩
    rw [(ih _).2.2]
    change a.key (a.pull _) = a.key (a.pull (relativeB m (a.push (a.pull _))))
    rw [a.left]

def fromSolved (w : Word) := w.foldl advance (start solved)

theorem fixedBlock (w : Word) (u : Block) :
    (fromSolved (w ++ turns u)).key = (fromSolved w).key := by
  unfold fromSolved
  rw [List.foldl_append]
  generalize List.foldl advance (start solved) w = c
  induction u generalizing c with
  | nil => rfl
  | cons m u ih =>
    change ((turns u).foldl advance (c.advance (move m))).key = _
    exact (ih _).trans (fixed c m)

/-- The two colours on adjacent corner stickers identify the original tip. -/
theorem samePull {w v : Word} (sameState : run solved w = run solved v) :
    (fromSolved w).pull = (fromSolved v).pull := by
  have unique : ∀ i j, solved (tipSite 0 i) = solved (tipSite 0 j) →
      solved (tipSite 1 i) = solved (tipSite 1 j) → i = j := by decide +kernel
  funext i
  have hw := correct solved w i
  have hv := correct solved v i
  rw [sameState] at hw
  exact unique _ _ (hw.1.symm.trans hv.1) (hw.2.1.symm.trans hv.2.1)

/-- The orbit key computed along a word depends only on its endpoint. -/
theorem wellDefined {w v : Word} (sameState : run solved w = run solved v) :
    (fromSolved w).key = (fromSolved v).key := by
  have pull := samePull sameState
  funext i
  let j := (fromSolved v).push i
  have hw := (correct solved w j).2.2
  have hv := (correct solved v j).2.2
  rw [sameState] at hw
  have eq : (fromSolved w).key ((fromSolved w).pull j) =
      (fromSolved v).key ((fromSolved v).pull j) := hw.symm.trans hv
  rwa [pull,(fromSolved v).right] at eq

/-- The corner pullback of every face turn can be made with A turns alone. -/
def emulate (m : Move) : Block :=
  match m.val with
  | 0 => [0] | 1 => [1] | 2 => [2] | 3 => [0,2,5,6,4]
  | 4 => [0,3,6,7,4] | 5 => [3] | 6 => [0,1,7,5,4] | 7 => [1,0,6,4,5]
  | 8 => [4] | 9 => [5] | 10 => [6] | 11 => [0,2,1,6,4]
  | 12 => [0,3,2,7,4] | 13 => [7] | 14 => [0,1,3,5,4] | _ => [1,0,2,4,5]

set_option maxHeartbeats 5000000 in
theorem emulates : ∀ m i, cWord (emulate m) i = corner m i := by decide +kernel

theorem pullWord (w : Word) (c : Cursor) :
    (w.foldl advance c).pull = c.pull ∘ cWord (w.flatMap emulate) := by
  induction w generalizing c with
  | nil => rfl
  | cons m w ih =>
    rw [List.foldl_cons,ih,List.flatMap_cons,c_append]
    funext i
    simp [advance,emulates]

theorem pullA (w : Word) (u : Block) :
    (fromSolved (w ++ turns u)).pull = (fromSolved w).pull ∘ cWord u := by
  unfold fromSolved
  rw [List.foldl_append]
  generalize List.foldl advance (start solved) w = c
  induction u generalizing c with
  | nil => rfl
  | cons m u ih =>
    change ((turns u).foldl advance (c.advance (move m))).pull = _
    rw [ih]
    rfl

/-- Match any legal corner arrangement and any prescribed four trits
    simultaneously by applying a word of at most eleven A turns. -/
theorem adjust (w v : Word) (e : Edge) :
    ∃ u : Block, u.length ≤ 11 ∧
      (fromSolved (w ++ turns u)).pull = (fromSolved v).pull ∧ eWord u = e := by
  let a := w.flatMap emulate
  let b := v.flatMap emulate
  obtain ⟨c,hc⟩ := Shell.represented HA.valid (back a ++ b)
  have hit : (Shell.reach c).testBit (Shell.addr 11 e) = true := by
    rw [Shell.reach,Nat.testBit_or,Bool.or_eq_true]
    exact Or.inr ((by decide +kernel : ∀ f : Edge,
      (((2^81-1) <<< 891) : Nat).testBit (Shell.addr 11 f) = true) _)
  obtain ⟨u,hl,hu,he⟩ := Shell.witness HA.valid 11 (by decide) c e hit
  refine ⟨u,hl,?_,he⟩
  rw [pullA,hu,hc,c_append]
  unfold fromSolved
  rw [pullWord,pullWord]
  funext i
  exact c_back a (cWord b i)

def RingShift (w v : Word) (e : Edge) : Prop :=
  ∀ r f i, run solved v (ringSite r f i) =
    run solved w (ringSite r f (i + offset e f))

/-- A complete invariant of right H_A orbits in the native spatial frame.
    Compare B keys and reduce the four edge/centre rings up to simultaneous
    cyclic shifts within each ring. The witness costs at most 11 turns. -/
theorem orbit (w v : Word) :
    (∃ u : Block, u.length ≤ 11 ∧ run solved (w ++ turns u) = run solved v) ↔
      (fromSolved w).key = (fromSolved v).key ∧ ∃ e, RingShift w v e := by
  constructor
  · rintro ⟨u,_,hs⟩
    refine ⟨(fixedBlock w u).symm.trans (wellDefined hs),eWord u,?_⟩
    intro r f i
    rw [← hs,run_append]
    exact rings u _ _ _ _
  · rintro ⟨hk,e,hr⟩
    obtain ⟨u,hl,hp,he⟩ := adjust w v e
    have hku := (fixedBlock w u).trans hk
    refine ⟨u,hl,?_⟩
    funext j
    rcases partition j with ⟨r,i,rfl⟩ | ⟨r,f,i,rfl⟩
    · have hw := correct solved (w ++ turns u) i
      have hv := correct solved v i
      unfold fromSolved at hp hku
      rw [hp,hku] at hw
      rcases (by decide : ∀ x : Fin 3, x = 0 ∨ x = 1 ∨ x = 2) r with rfl|rfl|rfl
      · exact hw.1.trans hv.1.symm
      · exact hw.2.1.trans hv.2.1.symm
      · exact hw.2.2.trans hv.2.2.symm
    · rw [run_append,turns,rings,he,hr]

/-- A generated word can be inverted, at no extra cost, to give a solution. -/
theorem solve (w : Word) {n : Nat} (h : w.length ≤ n) : within (run solved w) n := by
  have backtrack : ∀ (u : Word) (s : State),
      run (run s u) (u.reverse.map inverse) = s := by
    intro u
    induction u with
    | nil => exact fun _ => rfl
    | cons m u ih =>
      intro s
      rw [List.reverse_cons,List.map_append,run_append]
      change run (run (run (step s m) u) _) [inverse m] = _
      rw [ih]
      exact undo_step _ _
  refine ⟨w.reverse.map inverse,by simpa using h,?_⟩
  rw [backtrack]
  refine ⟨0,?_⟩
  funext i
  exact congrArg solved ((by decide +kernel : ∀ j, j = Fin.ofNat 60 (readSite (frameRow 0) j)) i)

def sameOrbit (w v : Word) :=
  (fromSolved w).key = (fromSolved v).key ∧ ∃ e, RingShift w v e

/-- An 11-turn anchor covers its entire orbit at cost 22. -/
theorem eleven {w v : Word} (hs : sameOrbit w v) (hl : w.length ≤ 11) :
    within (run solved v) 22 := by
  obtain ⟨u,_,eq⟩ := (orbit w v).mpr hs
  rw [← eq,run_append]
  exact HA.oneAnchor _ (solve w hl) u

/-- Two 12-move anchors suffice when their corner pullbacks differ
    and are unrelated by the exceptional flip. No suffix words need be supplied. -/
theorem twoTwelves {a b v : Word} (hv : sameOrbit a v) (hb : sameOrbit a b)
    (ha12 : a.length ≤ 12) (hb12 : b.length ≤ 12)
    (ne : (fromSolved b).pull ≠ (fromSolved a).pull)
    (nf : (fromSolved b).pull ≠ (fromSolved a).pull ∘ flip) :
    within (run solved v) 22 := by
  obtain ⟨u,_,eq⟩ := (orbit a v).mpr hv
  obtain ⟨t,_,et⟩ := (orbit a b).mpr hb
  have hp := (samePull et).symm.trans (pullA a t)
  have hne : ¬paired t [] := by
    rintro (h|h)
    · rw [h] at hp
      exact ne hp
    · rw [h] at hp
      exact nf hp
  rw [← eq,run_append]
  rw [run_append] at et
  exact HA.twoAnchors _ t [] hne (et.symm ▸ solve b hb12) (solve a ha12) u

end Cursor
end Fto.Coverage
