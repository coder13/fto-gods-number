import Fto.RowKernel
import Fto.RowScan

namespace Fto.Physical.ProductGraph.BitDownhill

theorem sameNetworks (m : Move → Network) (g : Gen → Network) :
    RowKernel.combined m g = combined m g := by
  have eq : ∀ a, RowKernel.CentreGraph.word a = CentreGraph.word a := by decide +kernel
  funext c v
  rw [RowKernel.combined,combined,eq]
  rfl

theorem sameScan (p : Table) (w : C → Move → Network) (c : C) :
    RowKernel.scan p w c = scan p w c := by
  have same (xs : List (Fin 4127692800)) : RowKernel.seeds c xs = seeds c xs := by
    induction xs with
    | nil => rfl
    | cons i is ih =>
      rw [RowKernel.seeds,seeds,ih]
      rfl
  rw [RowKernel.scan,scan,same]
  rfl

theorem rowTransfer {p : Table} {m : Move → Network} {g : Gen → Network} {c : C}
    (checked : RowKernel.scan p (RowKernel.combined m g) c = true) :
    scan p (combined m g) c = true := by
  rwa [sameScan,sameNetworks] at checked

end Fto.Physical.ProductGraph.BitDownhill
