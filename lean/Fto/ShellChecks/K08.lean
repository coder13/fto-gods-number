import Fto.Shell
import Fto.ShellChecks.K06
namespace Fto.Shell.K08
set_option maxHeartbeats 50000000
set_option maxRecDepth 8192
theorem t7680 : part 7680 32 = true := by decide +kernel
theorem t7712 : part 7712 32 = true := by decide +kernel
theorem t7744 : part 7744 32 = true := by decide +kernel
theorem t7776 : part 7776 32 = true := by decide +kernel
theorem t7808 : part 7808 32 = true := by decide +kernel
theorem t7840 : part 7840 32 = true := by decide +kernel
theorem t7872 : part 7872 32 = true := by decide +kernel
theorem t7904 : part 7904 32 = true := by decide +kernel
theorem t7936 : part 7936 32 = true := by decide +kernel
theorem t7968 : part 7968 32 = true := by decide +kernel
theorem t8000 : part 8000 32 = true := by decide +kernel
theorem t8032 : part 8032 32 = true := by decide +kernel
theorem t8064 : part 8064 32 = true := by decide +kernel
theorem t8096 : part 8096 32 = true := by decide +kernel
theorem t8128 : part 8128 32 = true := by decide +kernel
theorem t8160 : part 8160 32 = true := by decide +kernel
theorem t8192 : part 8192 32 = true := by decide +kernel
theorem t8224 : part 8224 32 = true := by decide +kernel
theorem t8256 : part 8256 32 = true := by decide +kernel
theorem t8288 : part 8288 32 = true := by decide +kernel
theorem t8320 : part 8320 32 = true := by decide +kernel
theorem t8352 : part 8352 32 = true := by decide +kernel
theorem t8384 : part 8384 32 = true := by decide +kernel
theorem t8416 : part 8416 32 = true := by decide +kernel
theorem t8448 : part 8448 32 = true := by decide +kernel
theorem t8480 : part 8480 32 = true := by decide +kernel
theorem t8512 : part 8512 32 = true := by decide +kernel
theorem t8544 : part 8544 32 = true := by decide +kernel
theorem t8576 : part 8576 32 = true := by decide +kernel
theorem t8608 : part 8608 32 = true := by decide +kernel
theorem verified : Covered 7680 8640 :=
  (combine (combine (combine (combine (block 7680 t7680)
  (combine (block 7712 t7712)
  (block 7744 t7744)))
  (combine (combine (block 7776 t7776)
  (block 7808 t7808))
  (combine (block 7840 t7840)
  (block 7872 t7872))))
  (combine (combine (combine (block 7904 t7904)
  (block 7936 t7936))
  (combine (block 7968 t7968)
  (block 8000 t8000)))
  (combine (combine (block 8032 t8032)
  (block 8064 t8064))
  (combine (block 8096 t8096)
  (block 8128 t8128)))))
  (combine (combine (combine (block 8160 t8160)
  (combine (block 8192 t8192)
  (block 8224 t8224)))
  (combine (combine (block 8256 t8256)
  (block 8288 t8288))
  (combine (block 8320 t8320)
  (block 8352 t8352))))
  (combine (combine (combine (block 8384 t8384)
  (block 8416 t8416))
  (combine (block 8448 t8448)
  (block 8480 t8480)))
  (combine (combine (block 8512 t8512)
  (block 8544 t8544))
  (combine (block 8576 t8576)
  (block 8608 t8608))))))
end Fto.Shell.K08
