import RadiusNineHeads
namespace Fto.Construct23.RadiusNineData
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.RadiusNineCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000000
open Fto.Construct23.RadiusNineData
namespace S10
def rows0 : List Entry := [⟨9621,31,[0,2,7,5,6,3,5,4,3,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,14,3,7,4,7,14,12,7],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,4,15,12,15,12,15,6,3]⟩,⟨9623,74,[6,0,6,7,4,1,0,5,2,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,6,11,7,4,6,7,4],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,14,11,4,15,3,12,11,4]⟩,⟨9622,1,[2,7,0,6,1,2,1,6,3,1],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,6,7,14,11,4,11,15,4],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,11,15,11,6,4,14,7]⟩]
theorem cover0 : Covers 9600 32 rows0 := covers_of_rows _ _ _ (by decide +kernel)
theorem good0 : ∀ z ∈ rows0, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows0, FastGood z) z hz)
def rows1 : List Entry := [⟨9653,8,[7,4,5,2,5,4,3,6,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,4,3,14,15,12,6,7,4,3],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,6,15,12,15,14,15,11,4]⟩,⟨9656,37,[0,5,3,5,0,2,1,0,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,12,11,14,4,7,14,3,12,3],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,3,12,11,12,3,7,6]⟩]
theorem cover1 : Covers 9632 32 rows1 := covers_of_rows _ _ _ (by decide +kernel)
theorem good1 : ∀ z ∈ rows1, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows1, FastGood z) z hz)
def rows2 : List Entry := [⟨9675,6,[4,5,6,0,7,0,2,0,3,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,6,7,11,4,14,15,3],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,12,15,3,4,11,7]⟩]
theorem cover2 : Covers 9664 32 rows2 := covers_of_rows _ _ _ (by decide +kernel)
theorem good2 : ∀ z ∈ rows2, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows2, FastGood z) z hz)
def rows3 : List Entry := [⟨9718,0,[6,3,6,7,4,2,5,2,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,6,7,3,14,4,15,4,11],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,11,4,6,4,6,3,12,6]⟩]
theorem cover3 : Covers 9696 32 rows3 := covers_of_rows _ _ _ (by decide +kernel)
theorem good3 : ∀ z ∈ rows3, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows3, FastGood z) z hz)
def rows4 : List Entry := [⟨9730,13,[0,3,5,6,7,1,6,4,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,12,7,6,4,11,6,11,6],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,4,15,4,11,4,11,15,12]⟩,⟨9745,9,[0,3,6,0,7,2,5,2,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,4,15,12,6,7,4,14,7,4],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,6,11,4,15,3,6,15,6]⟩,⟨9753,52,[4,7,6,3,4,3,1,4,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,6,4,14,15,14,4,14,3,12],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,12,7,6,15,6,4,15,14,3]⟩,⟨9758,0,[2,5,3,5,7,6,1,4,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,12,7,6,7,6,12,7,6,4],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,3,12,11,6,3,12,14,11]⟩,⟨9753,0,[2,7,0,2,5,2,0,3,0,1],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,15,11,6,3,7,12,14],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,7,6,15,11,4,6,3,6]⟩]
theorem cover4 : Covers 9728 32 rows4 := covers_of_rows _ _ _ (by decide +kernel)
theorem good4 : ∀ z ∈ rows4, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows4, FastGood z) z hz)
def rows5 : List Entry := [⟨9769,18,[4,6,7,0,5,0,3,0,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,14,4,14,3,14,15,3,4,3],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,3,12,3,4,15,4,3]⟩]
theorem cover5 : Covers 9760 32 rows5 := covers_of_rows _ _ _ (by decide +kernel)
theorem good5 : ∀ z ∈ rows5, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows5, FastGood z) z hz)
def rows6 : List Entry := []
theorem cover6 : Covers 9792 32 rows6 := covers_of_rows _ _ _ (by decide +kernel)
theorem good6 : ∀ z ∈ rows6, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows6, FastGood z) z hz)
def rows7 : List Entry := [⟨9836,74,[1,7,6,3,6,0,7,5,2,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,15,12,15,3,7,14,3],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,4,14,11,7,11,7,3]⟩,⟨9830,57,[6,7,1,4,3,5,2,7,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,15,11,12,6,4,7,6,3],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,4,11,6,12,11,6,11,12]⟩,⟨9835,9,[0,3,2,7,2,5,0,6,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,7,12,14,3,15,6,3,7,3],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,4,14,3,15,3,6,3,15]⟩,⟨9830,68,[1,2,4,1,4,6,7,5,2,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,11,15,11,15,6,3,6],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,15,12,6,15,4,6,11,12]⟩,⟨9844,2,[2,5,0,6,3,2,7,6,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,7,11,7,4,14,4,6,7],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,6,15,14,7,11,4]⟩,⟨9830,76,[7,6,0,7,6,4,3,2,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,15,12,14,15,3,7,4],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,7,11,6,7,11,12,6]⟩]
theorem cover7 : Covers 9824 32 rows7 := covers_of_rows _ _ _ (by decide +kernel)
theorem good7 : ∀ z ∈ rows7, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows7, FastGood z) z hz)
def rows8 : List Entry := []
theorem cover8 : Covers 9856 32 rows8 := covers_of_rows _ _ _ (by decide +kernel)
theorem good8 : ∀ z ∈ rows8, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows8, FastGood z) z hz)
def rows9 : List Entry := []
theorem cover9 : Covers 9888 32 rows9 := covers_of_rows _ _ _ (by decide +kernel)
theorem good9 : ∀ z ∈ rows9, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows9, FastGood z) z hz)
def rows10 : List Entry := [⟨9932,0,[0,5,2,7,0,2,1,2,3,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,7,14,3,12,7,6,7,11],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,12,3,6,3,6,12,3,6]⟩,⟨9932,1,[2,7,0,2,5,2,3,4,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,14,12,15,3,4,7,12,6],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,6,3,15,6,15,6,15,4]⟩,⟨9944,0,[3,5,4,7,1,6,0,5,2,1],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,7,14,11,7,6,12,7,3],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,12,11,7,14,12,3,15,6]⟩,⟨9944,54,[3,6,4,3,4,2,1,0,5,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,12,11,6,11,12,11,6,4],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,15,12,3,7,3,14,12,3]⟩]
theorem cover10 : Covers 9920 32 rows10 := covers_of_rows _ _ _ (by decide +kernel)
theorem good10 : ∀ z ∈ rows10, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows10, FastGood z) z hz)
def rows11 : List Entry := [⟨9975,68,[4,5,0,5,7,0,7,2,3,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,12,3,14,4,7,14,3,6],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,6,15,11,6,15,12]⟩,⟨9976,50,[3,1,4,3,4,5,6,7,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,12,6,7,4,11,14,7,6],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,15,4,14,15,12,14,12,7,11]⟩,⟨9975,0,[6,4,7,1,0,3,5,4,2,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,3,15,4,11,7,6,4,14],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,12,7,14,11,12,15,6,3]⟩,⟨9976,52,[6,5,0,6,5,4,2,1,3,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,12,14,15,11,4,11,14,4],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,11,7,14,3,14,11,7,11]⟩,⟨9976,45,[5,6,3,4,2,7,1,6,3,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,7,11,14,3,7,14,12],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,12,7,12,14,4,14,7,12]⟩]
theorem cover11 : Covers 9952 32 rows11 := covers_of_rows _ _ _ (by decide +kernel)
theorem good11 : ∀ z ∈ rows11, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows11, FastGood z) z hz)
def rows12 : List Entry := [⟨9996,26,[5,0,5,6,4,3,0,7,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,4,11,6,7,6,7,11,6,3],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,7,6,15,3,6,7,3,7,6]⟩]
theorem cover12 : Covers 9984 32 rows12 := covers_of_rows _ _ _ (by decide +kernel)
theorem good12 : ∀ z ∈ rows12, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows12, FastGood z) z hz)
def rows13 : List Entry := [⟨10034,9,[6,3,4,2,3,4,2,0,3,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,3,15,4,7,3,4,3,7],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,15,11,14,11,4,15,3,6,3]⟩,⟨10034,0,[6,3,1,7,5,3,4,2,7,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,3,15,6,3,7,3,12,14],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,15,12,3,15,12,15,11]⟩]
theorem cover13 : Covers 10016 32 rows13 := covers_of_rows _ _ _ (by decide +kernel)
theorem good13 : ∀ z ∈ rows13, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows13, FastGood z) z hz)
def rows14 : List Entry := []
theorem cover14 : Covers 10048 32 rows14 := covers_of_rows _ _ _ (by decide +kernel)
theorem good14 : ∀ z ∈ rows14, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows14, FastGood z) z hz)
def rows15 : List Entry := []
theorem cover15 : Covers 10080 32 rows15 := covers_of_rows _ _ _ (by decide +kernel)
theorem good15 : ∀ z ∈ rows15, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows15, FastGood z) z hz)
def rows16 : List Entry := [⟨10136,0,[0,3,6,5,6,3,6,4,3,1],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,6,7,6,3,6,15,12,11],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,6,11,7,6,4,6,15,3]⟩,⟨10142,27,[6,0,7,6,0,6,5,7,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,4,15,14,4,3,14,11,7],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,6,4,3,14,15,11,6,7]⟩,⟨10136,6,[1,7,4,1,4,3,2,0,6,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,6,11,7,11,14,4,15,11],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,6,12,15,11,14,7,4,3]⟩]
theorem cover16 : Covers 10112 32 rows16 := covers_of_rows _ _ _ (by decide +kernel)
theorem good16 : ∀ z ∈ rows16, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows16, FastGood z) z hz)
def rows17 : List Entry := [⟨10157,15,[6,1,4,3,4,6,7,0,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,11,7,4,3,12,11,4,3],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,7,6,7,11,14,15,3]⟩,⟨10157,44,[2,3,4,2,4,7,5,6,3,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,3,12,7,12,11,6,11],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,6,12,15,11,15,4]⟩,⟨10146,50,[3,2,4,5,0,2,1,0,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,14,7,3,6,11,7,6,11],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,7,14,11,4,7,14,4]⟩,⟨10146,0,[5,4,6,3,0,2,7,4,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,14,4,15,4,14,7,14],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,15,3,14,4,15,11,15,6]⟩,⟨10157,70,[5,7,0,5,7,4,1,3,2,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,12,7,12,6,11,6,11],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,4,15,14,15,12,3]⟩]
theorem cover17 : Covers 10144 32 rows17 := covers_of_rows _ _ _ (by decide +kernel)
theorem good17 : ∀ z ∈ rows17, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows17, FastGood z) z hz)
def rows18 : List Entry := [⟨10200,20,[1,7,2,3,5,0,5,2,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,14,12,11,12,6,15,4],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,6,7,12,6,12,3,6,7,3]⟩]
theorem cover18 : Covers 10176 32 rows18 := covers_of_rows _ _ _ (by decide +kernel)
theorem good18 : ∀ z ∈ rows18, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows18, FastGood z) z hz)
def rows19 : List Entry := [⟨10236,27,[5,0,5,7,4,1,4,7,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,14,7,3,14,4,3,15,3,4],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,11,15,14,15,3,14,15,4]⟩,⟨10236,0,[5,2,5,6,0,6,0,5,2,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,3,12,3,15,12,7,3,4],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,12,3,12,14,7,6,11,15]⟩]
theorem cover19 : Covers 10208 32 rows19 := covers_of_rows _ _ _ (by decide +kernel)
theorem good19 : ∀ z ∈ rows19, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows19, FastGood z) z hz)
def rows20 : List Entry := [⟨10250,62,[2,5,7,1,7,0,5,6,3,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,12,7,12,14,11,15],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,11,15,14,3,15,3,15,3]⟩,⟨10270,1,[1,7,6,1,3,2,7,0,3,1],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,14,7,11,4,11,6,15,4],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,15,12,3,6,12,14,7]⟩]
theorem cover20 : Covers 10240 32 rows20 := covers_of_rows _ _ _ (by decide +kernel)
theorem good20 : ∀ z ∈ rows20, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows20, FastGood z) z hz)
def rows21 : List Entry := []
theorem cover21 : Covers 10272 32 rows21 := covers_of_rows _ _ _ (by decide +kernel)
theorem good21 : ∀ z ∈ rows21, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows21, FastGood z) z hz)
def rows22 : List Entry := []
theorem cover22 : Covers 10304 32 rows22 := covers_of_rows _ _ _ (by decide +kernel)
theorem good22 : ∀ z ∈ rows22, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows22, FastGood z) z hz)
def rows23 : List Entry := [⟨10353,2,[1,7,0,5,2,1,6,5,3,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,3,15,12,14,3,7,6],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,3,6,12,7,14,12,3,15]⟩]
theorem cover23 : Covers 10336 32 rows23 := covers_of_rows _ _ _ (by decide +kernel)
theorem good23 : ∀ z ∈ rows23, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows23, FastGood z) z hz)
def rows24 : List Entry := [⟨10374,3,[7,6,7,1,4,6,3,6,3,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,3,12,7,4,6,15,11,14],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,15,12,3,15,12,15,11,4]⟩]
theorem cover24 : Covers 10368 32 rows24 := covers_of_rows _ _ _ (by decide +kernel)
theorem good24 : ∀ z ∈ rows24, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows24, FastGood z) z hz)
def rows25 : List Entry := [⟨10425,0,[2,7,0,5,7,6,0,7,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,7,6,15,4,14,11,4,3],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,15,14,15,11,4,15,3,6]⟩]
theorem cover25 : Covers 10400 32 rows25 := covers_of_rows _ _ _ (by decide +kernel)
theorem good25 : ∀ z ∈ rows25, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows25, FastGood z) z hz)
def rows26 : List Entry := [⟨10450,76,[4,5,7,1,4,1,2,4,2,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,14,3,12,7,3,7,11,4],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,4,15,14,12,6,4,3,14,4]⟩,⟨10450,0,[4,7,0,2,5,4,6,1,0,3],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,7,6,4,7,6,7,4,6],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,6,15,14,7,11,4,3]⟩]
theorem cover26 : Covers 10432 32 rows26 := covers_of_rows _ _ _ (by decide +kernel)
theorem good26 : ∀ z ∈ rows26, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows26, FastGood z) z hz)
def rows27 : List Entry := [⟨10495,27,[0,1,3,5,3,6,0,7,2,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,11,15,3,6,11,7,3,12],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,3,12,15,6,11,7,12]⟩]
theorem cover27 : Covers 10464 32 rows27 := covers_of_rows _ _ _ (by decide +kernel)
theorem good27 : ∀ z ∈ rows27, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows27, FastGood z) z hz)
def rows28 : List Entry := [⟨10513,0,[7,6,5,0,6,3,0,1,6,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,15,6,4,15,6,4,15,6],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,14,11,4,14,15,6,3,7,6]⟩]
theorem cover28 : Covers 10496 32 rows28 := covers_of_rows _ _ _ (by decide +kernel)
theorem good28 : ∀ z ∈ rows28, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows28, FastGood z) z hz)
def rows29 : List Entry := [⟨10548,6,[2,4,5,3,2,5,7,2,1,0],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,15,4,11,6,3,6,7,6],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,7,6,12,15,14,4]⟩,⟨10547,1,[5,6,5,7,5,2,5,3,0,1],[12,10,4,5,10,11,4,15,4,10,7,13,7,13,3,15,4,11,7,6,4,14,3],[3,9,12,8,13,2,3,9,6,3,15,4,15,13,7,6,15,14,15,4,3,7]⟩]
theorem cover29 : Covers 10528 32 rows29 := covers_of_rows _ _ _ (by decide +kernel)
theorem good29 : ∀ z ∈ rows29, Good a₀ a₁ r₀ r₁ z := fun z hz => fast_sound ((by decide +kernel : ∀ z ∈ rows29, FastGood z) z hz)
def rows : List Entry := ((((rows0 ++ (rows1 ++ rows2)) ++ ((rows3 ++ rows4) ++ (rows5 ++ rows6))) ++ (((rows7 ++ rows8) ++ (rows9 ++ rows10)) ++ ((rows11 ++ rows12) ++ (rows13 ++ rows14)))) ++ (((rows15 ++ (rows16 ++ rows17)) ++ ((rows18 ++ rows19) ++ (rows20 ++ rows21))) ++ (((rows22 ++ rows23) ++ (rows24 ++ rows25)) ++ ((rows26 ++ rows27) ++ (rows28 ++ rows29)))))
theorem covered : Covers 9600 960 rows := (covers_join (covers_join (covers_join (covers_join cover0 (covers_join cover1 cover2)) (covers_join (covers_join cover3 cover4) (covers_join cover5 cover6))) (covers_join (covers_join (covers_join cover7 cover8) (covers_join cover9 cover10)) (covers_join (covers_join cover11 cover12) (covers_join cover13 cover14)))) (covers_join (covers_join (covers_join cover15 (covers_join cover16 cover17)) (covers_join (covers_join cover18 cover19) (covers_join cover20 cover21))) (covers_join (covers_join (covers_join cover22 cover23) (covers_join cover24 cover25)) (covers_join (covers_join cover26 cover27) (covers_join cover28 cover29)))))
theorem valid : ∀ z ∈ rows, Good a₀ a₁ r₀ r₁ z := (good_join (good_join (good_join (good_join good0 (good_join good1 good2)) (good_join (good_join good3 good4) (good_join good5 good6))) (good_join (good_join (good_join good7 good8) (good_join good9 good10)) (good_join (good_join good11 good12) (good_join good13 good14)))) (good_join (good_join (good_join good15 (good_join good16 good17)) (good_join (good_join good18 good19) (good_join good20 good21))) (good_join (good_join (good_join good22 good23) (good_join good24 good25)) (good_join (good_join good26 good27) (good_join good28 good29)))))
end S10
end Fto.Construct23.RadiusNineData
