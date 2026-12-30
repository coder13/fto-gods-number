import Fto.Shell
import Fto.ShellChecks.K07
namespace Fto.Shell.K09
set_option maxHeartbeats 50000000
set_option maxRecDepth 8192
theorem t8640 : part 8640 32 = true := by decide +kernel
theorem t8672 : part 8672 32 = true := by decide +kernel
theorem t8704 : part 8704 32 = true := by decide +kernel
theorem t8736 : part 8736 32 = true := by decide +kernel
theorem t8768 : part 8768 32 = true := by decide +kernel
theorem t8800 : part 8800 32 = true := by decide +kernel
theorem t8832 : part 8832 32 = true := by decide +kernel
theorem t8864 : part 8864 32 = true := by decide +kernel
theorem t8896 : part 8896 32 = true := by decide +kernel
theorem t8928 : part 8928 32 = true := by decide +kernel
theorem t8960 : part 8960 32 = true := by decide +kernel
theorem t8992 : part 8992 32 = true := by decide +kernel
theorem t9024 : part 9024 32 = true := by decide +kernel
theorem t9056 : part 9056 32 = true := by decide +kernel
theorem t9088 : part 9088 32 = true := by decide +kernel
theorem t9120 : part 9120 32 = true := by decide +kernel
theorem t9152 : part 9152 32 = true := by decide +kernel
theorem t9184 : part 9184 32 = true := by decide +kernel
theorem t9216 : part 9216 32 = true := by decide +kernel
theorem t9248 : part 9248 32 = true := by decide +kernel
theorem t9280 : part 9280 32 = true := by decide +kernel
theorem t9312 : part 9312 32 = true := by decide +kernel
theorem t9344 : part 9344 32 = true := by decide +kernel
theorem t9376 : part 9376 32 = true := by decide +kernel
theorem t9408 : part 9408 32 = true := by decide +kernel
theorem t9440 : part 9440 32 = true := by decide +kernel
theorem t9472 : part 9472 32 = true := by decide +kernel
theorem t9504 : part 9504 32 = true := by decide +kernel
theorem t9536 : part 9536 32 = true := by decide +kernel
theorem t9568 : part 9568 32 = true := by decide +kernel
theorem verified : Covered 8640 9600 :=
  (combine (combine (combine (combine (block 8640 t8640)
  (combine (block 8672 t8672)
  (block 8704 t8704)))
  (combine (combine (block 8736 t8736)
  (block 8768 t8768))
  (combine (block 8800 t8800)
  (block 8832 t8832))))
  (combine (combine (combine (block 8864 t8864)
  (block 8896 t8896))
  (combine (block 8928 t8928)
  (block 8960 t8960)))
  (combine (combine (block 8992 t8992)
  (block 9024 t9024))
  (combine (block 9056 t9056)
  (block 9088 t9088)))))
  (combine (combine (combine (block 9120 t9120)
  (combine (block 9152 t9152)
  (block 9184 t9184)))
  (combine (combine (block 9216 t9216)
  (block 9248 t9248))
  (combine (block 9280 t9280)
  (block 9312 t9312))))
  (combine (combine (combine (block 9344 t9344)
  (block 9376 t9376))
  (combine (block 9408 t9408)
  (block 9440 t9440)))
  (combine (combine (block 9472 t9472)
  (block 9504 t9504))
  (combine (block 9536 t9536)
  (block 9568 t9568))))))
end Fto.Shell.K09
