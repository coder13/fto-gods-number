import Fto.Shell
import Fto.ShellChecks.K02
namespace Fto.Shell.K04
set_option maxHeartbeats 50000000
set_option maxRecDepth 8192
theorem t3840 : part 3840 32 = true := by decide +kernel
theorem t3872 : part 3872 32 = true := by decide +kernel
theorem t3904 : part 3904 32 = true := by decide +kernel
theorem t3936 : part 3936 32 = true := by decide +kernel
theorem t3968 : part 3968 32 = true := by decide +kernel
theorem t4000 : part 4000 32 = true := by decide +kernel
theorem t4032 : part 4032 32 = true := by decide +kernel
theorem t4064 : part 4064 32 = true := by decide +kernel
theorem t4096 : part 4096 32 = true := by decide +kernel
theorem t4128 : part 4128 32 = true := by decide +kernel
theorem t4160 : part 4160 32 = true := by decide +kernel
theorem t4192 : part 4192 32 = true := by decide +kernel
theorem t4224 : part 4224 32 = true := by decide +kernel
theorem t4256 : part 4256 32 = true := by decide +kernel
theorem t4288 : part 4288 32 = true := by decide +kernel
theorem t4320 : part 4320 32 = true := by decide +kernel
theorem t4352 : part 4352 32 = true := by decide +kernel
theorem t4384 : part 4384 32 = true := by decide +kernel
theorem t4416 : part 4416 32 = true := by decide +kernel
theorem t4448 : part 4448 32 = true := by decide +kernel
theorem t4480 : part 4480 32 = true := by decide +kernel
theorem t4512 : part 4512 32 = true := by decide +kernel
theorem t4544 : part 4544 32 = true := by decide +kernel
theorem t4576 : part 4576 32 = true := by decide +kernel
theorem t4608 : part 4608 32 = true := by decide +kernel
theorem t4640 : part 4640 32 = true := by decide +kernel
theorem t4672 : part 4672 32 = true := by decide +kernel
theorem t4704 : part 4704 32 = true := by decide +kernel
theorem t4736 : part 4736 32 = true := by decide +kernel
theorem t4768 : part 4768 32 = true := by decide +kernel
theorem verified : Covered 3840 4800 :=
  (combine (combine (combine (combine (block 3840 t3840)
  (combine (block 3872 t3872)
  (block 3904 t3904)))
  (combine (combine (block 3936 t3936)
  (block 3968 t3968))
  (combine (block 4000 t4000)
  (block 4032 t4032))))
  (combine (combine (combine (block 4064 t4064)
  (block 4096 t4096))
  (combine (block 4128 t4128)
  (block 4160 t4160)))
  (combine (combine (block 4192 t4192)
  (block 4224 t4224))
  (combine (block 4256 t4256)
  (block 4288 t4288)))))
  (combine (combine (combine (block 4320 t4320)
  (combine (block 4352 t4352)
  (block 4384 t4384)))
  (combine (combine (block 4416 t4416)
  (block 4448 t4448))
  (combine (block 4480 t4480)
  (block 4512 t4512))))
  (combine (combine (combine (block 4544 t4544)
  (block 4576 t4576))
  (combine (block 4608 t4608)
  (block 4640 t4640)))
  (combine (combine (block 4672 t4672)
  (block 4704 t4704))
  (combine (block 4736 t4736)
  (block 4768 t4768))))))
end Fto.Shell.K04
