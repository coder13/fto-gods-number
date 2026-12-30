import Fto.Shell
import Fto.ShellChecks.K08
namespace Fto.Shell.K10
set_option maxHeartbeats 50000000
set_option maxRecDepth 8192
theorem t9600 : part 9600 32 = true := by decide +kernel
theorem t9632 : part 9632 32 = true := by decide +kernel
theorem t9664 : part 9664 32 = true := by decide +kernel
theorem t9696 : part 9696 32 = true := by decide +kernel
theorem t9728 : part 9728 32 = true := by decide +kernel
theorem t9760 : part 9760 32 = true := by decide +kernel
theorem t9792 : part 9792 32 = true := by decide +kernel
theorem t9824 : part 9824 32 = true := by decide +kernel
theorem t9856 : part 9856 32 = true := by decide +kernel
theorem t9888 : part 9888 32 = true := by decide +kernel
theorem t9920 : part 9920 32 = true := by decide +kernel
theorem t9952 : part 9952 32 = true := by decide +kernel
theorem t9984 : part 9984 32 = true := by decide +kernel
theorem t10016 : part 10016 32 = true := by decide +kernel
theorem t10048 : part 10048 32 = true := by decide +kernel
theorem t10080 : part 10080 32 = true := by decide +kernel
theorem t10112 : part 10112 32 = true := by decide +kernel
theorem t10144 : part 10144 32 = true := by decide +kernel
theorem t10176 : part 10176 32 = true := by decide +kernel
theorem t10208 : part 10208 32 = true := by decide +kernel
theorem t10240 : part 10240 32 = true := by decide +kernel
theorem t10272 : part 10272 32 = true := by decide +kernel
theorem t10304 : part 10304 32 = true := by decide +kernel
theorem t10336 : part 10336 32 = true := by decide +kernel
theorem t10368 : part 10368 32 = true := by decide +kernel
theorem t10400 : part 10400 32 = true := by decide +kernel
theorem t10432 : part 10432 32 = true := by decide +kernel
theorem t10464 : part 10464 32 = true := by decide +kernel
theorem t10496 : part 10496 32 = true := by decide +kernel
theorem t10528 : part 10528 32 = true := by decide +kernel
theorem verified : Covered 9600 10560 :=
  (combine (combine (combine (combine (block 9600 t9600)
  (combine (block 9632 t9632)
  (block 9664 t9664)))
  (combine (combine (block 9696 t9696)
  (block 9728 t9728))
  (combine (block 9760 t9760)
  (block 9792 t9792))))
  (combine (combine (combine (block 9824 t9824)
  (block 9856 t9856))
  (combine (block 9888 t9888)
  (block 9920 t9920)))
  (combine (combine (block 9952 t9952)
  (block 9984 t9984))
  (combine (block 10016 t10016)
  (block 10048 t10048)))))
  (combine (combine (combine (block 10080 t10080)
  (combine (block 10112 t10112)
  (block 10144 t10144)))
  (combine (combine (block 10176 t10176)
  (block 10208 t10208))
  (combine (block 10240 t10240)
  (block 10272 t10272))))
  (combine (combine (combine (block 10304 t10304)
  (block 10336 t10336))
  (combine (block 10368 t10368)
  (block 10400 t10400)))
  (combine (combine (block 10432 t10432)
  (block 10464 t10464))
  (combine (block 10496 t10496)
  (block 10528 t10528))))))
end Fto.Shell.K10
