import Fto.Shell
import Fto.ShellChecks.K03
namespace Fto.Shell.K05
set_option maxHeartbeats 50000000
set_option maxRecDepth 8192
theorem t4800 : part 4800 32 = true := by decide +kernel
theorem t4832 : part 4832 32 = true := by decide +kernel
theorem t4864 : part 4864 32 = true := by decide +kernel
theorem t4896 : part 4896 32 = true := by decide +kernel
theorem t4928 : part 4928 32 = true := by decide +kernel
theorem t4960 : part 4960 32 = true := by decide +kernel
theorem t4992 : part 4992 32 = true := by decide +kernel
theorem t5024 : part 5024 32 = true := by decide +kernel
theorem t5056 : part 5056 32 = true := by decide +kernel
theorem t5088 : part 5088 32 = true := by decide +kernel
theorem t5120 : part 5120 32 = true := by decide +kernel
theorem t5152 : part 5152 32 = true := by decide +kernel
theorem t5184 : part 5184 32 = true := by decide +kernel
theorem t5216 : part 5216 32 = true := by decide +kernel
theorem t5248 : part 5248 32 = true := by decide +kernel
theorem t5280 : part 5280 32 = true := by decide +kernel
theorem t5312 : part 5312 32 = true := by decide +kernel
theorem t5344 : part 5344 32 = true := by decide +kernel
theorem t5376 : part 5376 32 = true := by decide +kernel
theorem t5408 : part 5408 32 = true := by decide +kernel
theorem t5440 : part 5440 32 = true := by decide +kernel
theorem t5472 : part 5472 32 = true := by decide +kernel
theorem t5504 : part 5504 32 = true := by decide +kernel
theorem t5536 : part 5536 32 = true := by decide +kernel
theorem t5568 : part 5568 32 = true := by decide +kernel
theorem t5600 : part 5600 32 = true := by decide +kernel
theorem t5632 : part 5632 32 = true := by decide +kernel
theorem t5664 : part 5664 32 = true := by decide +kernel
theorem t5696 : part 5696 32 = true := by decide +kernel
theorem t5728 : part 5728 32 = true := by decide +kernel
theorem verified : Covered 4800 5760 :=
  (combine (combine (combine (combine (block 4800 t4800)
  (combine (block 4832 t4832)
  (block 4864 t4864)))
  (combine (combine (block 4896 t4896)
  (block 4928 t4928))
  (combine (block 4960 t4960)
  (block 4992 t4992))))
  (combine (combine (combine (block 5024 t5024)
  (block 5056 t5056))
  (combine (block 5088 t5088)
  (block 5120 t5120)))
  (combine (combine (block 5152 t5152)
  (block 5184 t5184))
  (combine (block 5216 t5216)
  (block 5248 t5248)))))
  (combine (combine (combine (block 5280 t5280)
  (combine (block 5312 t5312)
  (block 5344 t5344)))
  (combine (combine (block 5376 t5376)
  (block 5408 t5408))
  (combine (block 5440 t5440)
  (block 5472 t5472))))
  (combine (combine (combine (block 5504 t5504)
  (block 5536 t5536))
  (combine (block 5568 t5568)
  (block 5600 t5600)))
  (combine (combine (block 5632 t5632)
  (block 5664 t5664))
  (combine (block 5696 t5696)
  (block 5728 t5728))))))
end Fto.Shell.K05
