import Fto.Shell
import Fto.ShellChecks.K09
namespace Fto.Shell.K11
set_option maxHeartbeats 50000000
set_option maxRecDepth 8192
theorem t10560 : part 10560 32 = true := by decide +kernel
theorem t10592 : part 10592 32 = true := by decide +kernel
theorem t10624 : part 10624 32 = true := by decide +kernel
theorem t10656 : part 10656 32 = true := by decide +kernel
theorem t10688 : part 10688 32 = true := by decide +kernel
theorem t10720 : part 10720 32 = true := by decide +kernel
theorem t10752 : part 10752 32 = true := by decide +kernel
theorem t10784 : part 10784 32 = true := by decide +kernel
theorem t10816 : part 10816 32 = true := by decide +kernel
theorem t10848 : part 10848 32 = true := by decide +kernel
theorem t10880 : part 10880 32 = true := by decide +kernel
theorem t10912 : part 10912 32 = true := by decide +kernel
theorem t10944 : part 10944 32 = true := by decide +kernel
theorem t10976 : part 10976 32 = true := by decide +kernel
theorem t11008 : part 11008 32 = true := by decide +kernel
theorem t11040 : part 11040 32 = true := by decide +kernel
theorem t11072 : part 11072 32 = true := by decide +kernel
theorem t11104 : part 11104 32 = true := by decide +kernel
theorem t11136 : part 11136 32 = true := by decide +kernel
theorem t11168 : part 11168 32 = true := by decide +kernel
theorem t11200 : part 11200 32 = true := by decide +kernel
theorem t11232 : part 11232 32 = true := by decide +kernel
theorem t11264 : part 11264 32 = true := by decide +kernel
theorem t11296 : part 11296 32 = true := by decide +kernel
theorem t11328 : part 11328 32 = true := by decide +kernel
theorem t11360 : part 11360 32 = true := by decide +kernel
theorem t11392 : part 11392 32 = true := by decide +kernel
theorem t11424 : part 11424 32 = true := by decide +kernel
theorem t11456 : part 11456 32 = true := by decide +kernel
theorem t11488 : part 11488 32 = true := by decide +kernel
theorem verified : Covered 10560 11520 :=
  (combine (combine (combine (combine (block 10560 t10560)
  (combine (block 10592 t10592)
  (block 10624 t10624)))
  (combine (combine (block 10656 t10656)
  (block 10688 t10688))
  (combine (block 10720 t10720)
  (block 10752 t10752))))
  (combine (combine (combine (block 10784 t10784)
  (block 10816 t10816))
  (combine (block 10848 t10848)
  (block 10880 t10880)))
  (combine (combine (block 10912 t10912)
  (block 10944 t10944))
  (combine (block 10976 t10976)
  (block 11008 t11008)))))
  (combine (combine (combine (block 11040 t11040)
  (combine (block 11072 t11072)
  (block 11104 t11104)))
  (combine (combine (block 11136 t11136)
  (block 11168 t11168))
  (combine (block 11200 t11200)
  (block 11232 t11232))))
  (combine (combine (combine (block 11264 t11264)
  (block 11296 t11296))
  (combine (block 11328 t11328)
  (block 11360 t11360)))
  (combine (combine (block 11392 t11392)
  (block 11424 t11424))
  (combine (block 11456 t11456)
  (block 11488 t11488))))))
end Fto.Shell.K11
