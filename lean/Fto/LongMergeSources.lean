import Fto.ManyMerge
import Fto.NonzeroKeys
import Fto.Long13List

namespace Fto.Physical.KeyBatch.Long13
set_option maxRecDepth 8192

def sources : Feed.Source := ⟨NonzeroKeys.retained ++ pages, by decide +kernel⟩

theorem unionOfMerge {ms : List (ManyMerge sources)}
    (ok : ms.all ManyMerge.ok = true)
    (sorted : ms.Pairwise (fun m u => m.separate u = true))
    (size : (ms.map ManyMerge.n).sum = (sources.val.map Page.count).sum) :
    (NonzeroKeys.known ++ pages.flatMap Page.entries).Nodup := by
  have h := ManyMerge.noDuplicates ok sorted size
  change ((NonzeroKeys.retained ++ pages).flatMap Page.entries).Nodup at h
  rw [List.flatMap_append] at h
  exact h

end Fto.Physical.KeyBatch.Long13
