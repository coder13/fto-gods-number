import Fto.Shell
import Fto.ShellChecks.K04
namespace Fto.Shell.K06
set_option maxHeartbeats 50000000
set_option maxRecDepth 8192
theorem t5760 : part 5760 32 = true := by decide +kernel
theorem t5792 : part 5792 32 = true := by decide +kernel
theorem t5824 : part 5824 32 = true := by decide +kernel
theorem t5856 : part 5856 32 = true := by decide +kernel
theorem t5888 : part 5888 32 = true := by decide +kernel
theorem t5920 : part 5920 32 = true := by decide +kernel
theorem t5952 : part 5952 32 = true := by decide +kernel
theorem t5984 : part 5984 32 = true := by decide +kernel
theorem t6016 : part 6016 32 = true := by decide +kernel
theorem t6048 : part 6048 32 = true := by decide +kernel
theorem t6080 : part 6080 32 = true := by decide +kernel
theorem t6112 : part 6112 32 = true := by decide +kernel
theorem t6144 : part 6144 32 = true := by decide +kernel
theorem t6176 : part 6176 32 = true := by decide +kernel
theorem t6208 : part 6208 32 = true := by decide +kernel
theorem t6240 : part 6240 32 = true := by decide +kernel
theorem t6272 : part 6272 32 = true := by decide +kernel
theorem t6304 : part 6304 32 = true := by decide +kernel
theorem t6336 : part 6336 32 = true := by decide +kernel
theorem t6368 : part 6368 32 = true := by decide +kernel
theorem t6400 : part 6400 32 = true := by decide +kernel
theorem t6432 : part 6432 32 = true := by decide +kernel
theorem t6464 : part 6464 32 = true := by decide +kernel
theorem t6496 : part 6496 32 = true := by decide +kernel
theorem t6528 : part 6528 32 = true := by decide +kernel
theorem t6560 : part 6560 32 = true := by decide +kernel
theorem t6592 : part 6592 32 = true := by decide +kernel
theorem t6624 : part 6624 32 = true := by decide +kernel
theorem t6656 : part 6656 32 = true := by decide +kernel
theorem t6688 : part 6688 32 = true := by decide +kernel
theorem verified : Covered 5760 6720 :=
  (combine (combine (combine (combine (block 5760 t5760)
  (combine (block 5792 t5792)
  (block 5824 t5824)))
  (combine (combine (block 5856 t5856)
  (block 5888 t5888))
  (combine (block 5920 t5920)
  (block 5952 t5952))))
  (combine (combine (combine (block 5984 t5984)
  (block 6016 t6016))
  (combine (block 6048 t6048)
  (block 6080 t6080)))
  (combine (combine (block 6112 t6112)
  (block 6144 t6144))
  (combine (block 6176 t6176)
  (block 6208 t6208)))))
  (combine (combine (combine (block 6240 t6240)
  (combine (block 6272 t6272)
  (block 6304 t6304)))
  (combine (combine (block 6336 t6336)
  (block 6368 t6368))
  (combine (block 6400 t6400)
  (block 6432 t6432))))
  (combine (combine (combine (block 6464 t6464)
  (block 6496 t6496))
  (combine (block 6528 t6528)
  (block 6560 t6560)))
  (combine (combine (block 6592 t6592)
  (block 6624 t6624))
  (combine (block 6656 t6656)
  (block 6688 t6688))))))
end Fto.Shell.K06
