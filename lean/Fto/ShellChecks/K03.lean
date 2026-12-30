import Fto.Shell
import Fto.ShellChecks.K01
namespace Fto.Shell.K03
set_option maxHeartbeats 50000000
set_option maxRecDepth 8192
theorem t2880 : part 2880 32 = true := by decide +kernel
theorem t2912 : part 2912 32 = true := by decide +kernel
theorem t2944 : part 2944 32 = true := by decide +kernel
theorem t2976 : part 2976 32 = true := by decide +kernel
theorem t3008 : part 3008 32 = true := by decide +kernel
theorem t3040 : part 3040 32 = true := by decide +kernel
theorem t3072 : part 3072 32 = true := by decide +kernel
theorem t3104 : part 3104 32 = true := by decide +kernel
theorem t3136 : part 3136 32 = true := by decide +kernel
theorem t3168 : part 3168 32 = true := by decide +kernel
theorem t3200 : part 3200 32 = true := by decide +kernel
theorem t3232 : part 3232 32 = true := by decide +kernel
theorem t3264 : part 3264 32 = true := by decide +kernel
theorem t3296 : part 3296 32 = true := by decide +kernel
theorem t3328 : part 3328 32 = true := by decide +kernel
theorem t3360 : part 3360 32 = true := by decide +kernel
theorem t3392 : part 3392 32 = true := by decide +kernel
theorem t3424 : part 3424 32 = true := by decide +kernel
theorem t3456 : part 3456 32 = true := by decide +kernel
theorem t3488 : part 3488 32 = true := by decide +kernel
theorem t3520 : part 3520 32 = true := by decide +kernel
theorem t3552 : part 3552 32 = true := by decide +kernel
theorem t3584 : part 3584 32 = true := by decide +kernel
theorem t3616 : part 3616 32 = true := by decide +kernel
theorem t3648 : part 3648 32 = true := by decide +kernel
theorem t3680 : part 3680 32 = true := by decide +kernel
theorem t3712 : part 3712 32 = true := by decide +kernel
theorem t3744 : part 3744 32 = true := by decide +kernel
theorem t3776 : part 3776 32 = true := by decide +kernel
theorem t3808 : part 3808 32 = true := by decide +kernel
theorem verified : Covered 2880 3840 :=
  (combine (combine (combine (combine (block 2880 t2880)
  (combine (block 2912 t2912)
  (block 2944 t2944)))
  (combine (combine (block 2976 t2976)
  (block 3008 t3008))
  (combine (block 3040 t3040)
  (block 3072 t3072))))
  (combine (combine (combine (block 3104 t3104)
  (block 3136 t3136))
  (combine (block 3168 t3168)
  (block 3200 t3200)))
  (combine (combine (block 3232 t3232)
  (block 3264 t3264))
  (combine (block 3296 t3296)
  (block 3328 t3328)))))
  (combine (combine (combine (block 3360 t3360)
  (combine (block 3392 t3392)
  (block 3424 t3424)))
  (combine (combine (block 3456 t3456)
  (block 3488 t3488))
  (combine (block 3520 t3520)
  (block 3552 t3552))))
  (combine (combine (combine (block 3584 t3584)
  (block 3616 t3616))
  (combine (block 3648 t3648)
  (block 3680 t3680)))
  (combine (combine (block 3712 t3712)
  (block 3744 t3744))
  (combine (block 3776 t3776)
  (block 3808 t3808))))))
end Fto.Shell.K03
