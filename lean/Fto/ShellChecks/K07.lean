import Fto.Shell
import Fto.ShellChecks.K05
namespace Fto.Shell.K07
set_option maxHeartbeats 50000000
set_option maxRecDepth 8192
theorem t6720 : part 6720 32 = true := by decide +kernel
theorem t6752 : part 6752 32 = true := by decide +kernel
theorem t6784 : part 6784 32 = true := by decide +kernel
theorem t6816 : part 6816 32 = true := by decide +kernel
theorem t6848 : part 6848 32 = true := by decide +kernel
theorem t6880 : part 6880 32 = true := by decide +kernel
theorem t6912 : part 6912 32 = true := by decide +kernel
theorem t6944 : part 6944 32 = true := by decide +kernel
theorem t6976 : part 6976 32 = true := by decide +kernel
theorem t7008 : part 7008 32 = true := by decide +kernel
theorem t7040 : part 7040 32 = true := by decide +kernel
theorem t7072 : part 7072 32 = true := by decide +kernel
theorem t7104 : part 7104 32 = true := by decide +kernel
theorem t7136 : part 7136 32 = true := by decide +kernel
theorem t7168 : part 7168 32 = true := by decide +kernel
theorem t7200 : part 7200 32 = true := by decide +kernel
theorem t7232 : part 7232 32 = true := by decide +kernel
theorem t7264 : part 7264 32 = true := by decide +kernel
theorem t7296 : part 7296 32 = true := by decide +kernel
theorem t7328 : part 7328 32 = true := by decide +kernel
theorem t7360 : part 7360 32 = true := by decide +kernel
theorem t7392 : part 7392 32 = true := by decide +kernel
theorem t7424 : part 7424 32 = true := by decide +kernel
theorem t7456 : part 7456 32 = true := by decide +kernel
theorem t7488 : part 7488 32 = true := by decide +kernel
theorem t7520 : part 7520 32 = true := by decide +kernel
theorem t7552 : part 7552 32 = true := by decide +kernel
theorem t7584 : part 7584 32 = true := by decide +kernel
theorem t7616 : part 7616 32 = true := by decide +kernel
theorem t7648 : part 7648 32 = true := by decide +kernel
theorem verified : Covered 6720 7680 :=
  (combine (combine (combine (combine (block 6720 t6720)
  (combine (block 6752 t6752)
  (block 6784 t6784)))
  (combine (combine (block 6816 t6816)
  (block 6848 t6848))
  (combine (block 6880 t6880)
  (block 6912 t6912))))
  (combine (combine (combine (block 6944 t6944)
  (block 6976 t6976))
  (combine (block 7008 t7008)
  (block 7040 t7040)))
  (combine (combine (block 7072 t7072)
  (block 7104 t7104))
  (combine (block 7136 t7136)
  (block 7168 t7168)))))
  (combine (combine (combine (block 7200 t7200)
  (combine (block 7232 t7232)
  (block 7264 t7264)))
  (combine (combine (block 7296 t7296)
  (block 7328 t7328))
  (combine (block 7360 t7360)
  (block 7392 t7392))))
  (combine (combine (combine (block 7424 t7424)
  (block 7456 t7456))
  (combine (block 7488 t7488)
  (block 7520 t7520)))
  (combine (combine (block 7552 t7552)
  (block 7584 t7584))
  (combine (block 7616 t7616)
  (block 7648 t7648))))))
end Fto.Shell.K07
