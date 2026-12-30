import Fto.Shell
namespace Fto.Shell.K01
set_option maxHeartbeats 50000000
set_option maxRecDepth 8192
theorem t960 : part 960 32 = true := by decide +kernel
theorem t992 : part 992 32 = true := by decide +kernel
theorem t1024 : part 1024 32 = true := by decide +kernel
theorem t1056 : part 1056 32 = true := by decide +kernel
theorem t1088 : part 1088 32 = true := by decide +kernel
theorem t1120 : part 1120 32 = true := by decide +kernel
theorem t1152 : part 1152 32 = true := by decide +kernel
theorem t1184 : part 1184 32 = true := by decide +kernel
theorem t1216 : part 1216 32 = true := by decide +kernel
theorem t1248 : part 1248 32 = true := by decide +kernel
theorem t1280 : part 1280 32 = true := by decide +kernel
theorem t1312 : part 1312 32 = true := by decide +kernel
theorem t1344 : part 1344 32 = true := by decide +kernel
theorem t1376 : part 1376 32 = true := by decide +kernel
theorem t1408 : part 1408 32 = true := by decide +kernel
theorem t1440 : part 1440 32 = true := by decide +kernel
theorem t1472 : part 1472 32 = true := by decide +kernel
theorem t1504 : part 1504 32 = true := by decide +kernel
theorem t1536 : part 1536 32 = true := by decide +kernel
theorem t1568 : part 1568 32 = true := by decide +kernel
theorem t1600 : part 1600 32 = true := by decide +kernel
theorem t1632 : part 1632 32 = true := by decide +kernel
theorem t1664 : part 1664 32 = true := by decide +kernel
theorem t1696 : part 1696 32 = true := by decide +kernel
theorem t1728 : part 1728 32 = true := by decide +kernel
theorem t1760 : part 1760 32 = true := by decide +kernel
theorem t1792 : part 1792 32 = true := by decide +kernel
theorem t1824 : part 1824 32 = true := by decide +kernel
theorem t1856 : part 1856 32 = true := by decide +kernel
theorem t1888 : part 1888 32 = true := by decide +kernel
theorem verified : Covered 960 1920 :=
  (combine (combine (combine (combine (block 960 t960)
  (combine (block 992 t992)
  (block 1024 t1024)))
  (combine (combine (block 1056 t1056)
  (block 1088 t1088))
  (combine (block 1120 t1120)
  (block 1152 t1152))))
  (combine (combine (combine (block 1184 t1184)
  (block 1216 t1216))
  (combine (block 1248 t1248)
  (block 1280 t1280)))
  (combine (combine (block 1312 t1312)
  (block 1344 t1344))
  (combine (block 1376 t1376)
  (block 1408 t1408)))))
  (combine (combine (combine (block 1440 t1440)
  (combine (block 1472 t1472)
  (block 1504 t1504)))
  (combine (combine (block 1536 t1536)
  (block 1568 t1568))
  (combine (block 1600 t1600)
  (block 1632 t1632))))
  (combine (combine (combine (block 1664 t1664)
  (block 1696 t1696))
  (combine (block 1728 t1728)
  (block 1760 t1760)))
  (combine (combine (block 1792 t1792)
  (block 1824 t1824))
  (combine (block 1856 t1856)
  (block 1888 t1888))))))
end Fto.Shell.K01
