import Fto.MixedCensus
import Fto.NonzeroCensus
import Fto.FourteenTail
import Fto.ClippedRanks

namespace Fto.Physical.KeyBatch.ExtendedFinish
open Algebra Coverage ProductGraph Projection SingleSide NonzeroKeys

/-- One catalogue of 13-turn anchors and one list of keys with a checked
23-turn solution for every displacement. Membership may use either kind
of alternate. -/
structure Layer where
  pages : List Page
  ok : pages.all (fun p => p.goodAt 13) = true
  certs : List MixedCensus.Cert
  aligned : certs.map MixedCensus.Cert.dst = pages

namespace Layer

def keys (s : Layer) := s.pages.flatMap Page.entries
def full (s : Layer) := MixedCensus.entries s.certs

theorem subset (s : Layer) : s.full.Sublist s.keys := by
  rw [keys,← s.aligned]
  exact MixedCensus.sublist _

theorem bounds (s : Layer) (unique : s.keys.Nodup)
    (xs : List Entry) (nd : xs.Nodup) (pending : ∀ x ∈ xs, x ∈ s.keys ∧ x ∉ s.full) :
    xs.length * Shell.tails.length ≤ (s.keys.length - s.full.length) * 32 := by
  have both : (xs ++ s.full).Nodup := by
    refine List.nodup_append.mpr ⟨nd,s.subset.nodup unique,?_⟩
    rintro x hx _ hy rfl
    exact (pending x hx).2 hy
  have h := both.length_le_of_subset (l₂ := s.keys) (by
    intro x hx
    rcases List.mem_append.mp hx with h|h
    · exact (pending x h).1
    exact s.subset.subset h)
  rw [List.length_append] at h
  rw [Shell.tail_size]
  omega

theorem listed (s : Layer) (tails : LongTail.Tails s.pages s.full)
    {x : Entry} (hx : x ∈ s.keys) : LongFamily.solves23 x := by
  by_cases h : x ∈ s.full
  · exact MixedCensus.solved s.certs x h
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp hx
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  intro a
  apply Classical.byContradiction
  intro bad
  obtain ⟨u,hu,shift⟩ := Tail23.anyTail (List.all_eq_true.mp s.ok p hp) i a bad
  exact bad (tails p hp i h u hu _ shift)

end Layer

/-- The 14-turn layer covers keys beyond the earlier lists. This
implication needs no global ordering or disjointness proof. -/
structure New14 where
  pages : List Page
  ok : pages.all (fun p => p.goodAt 14) = true
  paired : List Entry
  solved : ∀ x ∈ paired, LongFamily.solves23 x
  tails : FourteenTail.Tails pages paired

def Outside (a b : Layer) (f : New14) : Prop :=
  ∀ x : Entry, shortKey x ∨ longKey x → x ∉ ReturnUnion.reached → x ∉ known →
    x ∉ a.keys → x ∉ b.keys → x ∉ f.pages.flatMap Page.entries → LongFamily.solves23 x

theorem base (a b : Layer) (f : New14)
    (left : LongTail.Tails a.pages a.full) (right : LongTail.Tails b.pages b.full)
    (outside : Outside a b f) : Finish26.Keys := by
  have close (x : Entry) (key : shortKey x ∨ longKey x) : LongFamily.solves23 x := by
    by_cases h0 : x ∈ ReturnUnion.reached
    · exact fun z => weaken (ReturnUnion.listedShifts x h0 z) (by decide)
    by_cases h1 : x ∈ known
    · exact (NonzeroKeys.sound x h1).2
    by_cases h2 : x ∈ a.keys
    · exact a.listed left h2
    by_cases h3 : x ∈ b.keys
    · exact b.listed right h3
    by_cases h4 : x ∈ f.pages.flatMap Page.entries
    · exact FourteenTail.listed f.ok f.solved f.tails h4
    exact outside x key h0 h1 h2 h3 h4
  exact ⟨fun x h => close x (.inl h),fun x h => close x (.inr h)⟩

theorem finish {p : BitDownhill.Table} (l : BitDownhill.large p)
    {w : C → Move → BitDownhill.Network}
    (v : ∀ c m, BitDownhill.Verified c m (w c m))
    (ok : ∀ c, BitDownhill.scan p w c = true)
    (a b : Layer) (f : New14)
    (left : LongTail.Tails a.pages a.full) (right : LongTail.Tails b.pages b.full)
    (outside : Outside a b f)
    (deep : ∀ q, 10 ≤ BitDownhill.rank p q → q ∉ rareSlots →
      Fibre32 ((concrete (BitDownhill.clipped p)).rep q)) : upper 32 :=
  BitDownhill.finish l v ok (Finish26.base (base a b f left right outside)) deep

end Fto.Physical.KeyBatch.ExtendedFinish
