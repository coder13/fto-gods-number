import Fto.Shell
namespace Fto.Shell.K00
set_option maxHeartbeats 50000000
set_option maxRecDepth 8192
theorem t0 : part 0 32 = true := by decide +kernel
theorem t32 : part 32 32 = true := by decide +kernel
theorem t64 : part 64 32 = true := by decide +kernel
theorem t96 : part 96 32 = true := by decide +kernel
theorem t128 : part 128 32 = true := by decide +kernel
theorem t160 : part 160 32 = true := by decide +kernel
theorem t192 : part 192 32 = true := by decide +kernel
theorem t224 : part 224 32 = true := by decide +kernel
theorem t256 : part 256 32 = true := by decide +kernel
theorem t288 : part 288 32 = true := by decide +kernel
theorem t320 : part 320 32 = true := by decide +kernel
theorem t352 : part 352 32 = true := by decide +kernel
theorem t384 : part 384 32 = true := by decide +kernel
theorem t416 : part 416 32 = true := by decide +kernel
theorem t448 : part 448 32 = true := by decide +kernel
theorem t480 : part 480 32 = true := by decide +kernel
theorem t512 : part 512 32 = true := by decide +kernel
theorem t544 : part 544 32 = true := by decide +kernel
theorem t576 : part 576 32 = true := by decide +kernel
theorem t608 : part 608 32 = true := by decide +kernel
theorem t640 : part 640 32 = true := by decide +kernel
theorem t672 : part 672 32 = true := by decide +kernel
theorem t704 : part 704 32 = true := by decide +kernel
theorem t736 : part 736 32 = true := by decide +kernel
theorem t768 : part 768 32 = true := by decide +kernel
theorem t800 : part 800 32 = true := by decide +kernel
theorem t832 : part 832 32 = true := by decide +kernel
theorem t864 : part 864 32 = true := by decide +kernel
theorem t896 : part 896 32 = true := by decide +kernel
theorem t928 : part 928 32 = true := by decide +kernel
theorem verified : Covered 0 960 :=
  (combine (combine (combine (combine (block 0 t0)
  (combine (block 32 t32)
  (block 64 t64)))
  (combine (combine (block 96 t96)
  (block 128 t128))
  (combine (block 160 t160)
  (block 192 t192))))
  (combine (combine (combine (block 224 t224)
  (block 256 t256))
  (combine (block 288 t288)
  (block 320 t320)))
  (combine (combine (block 352 t352)
  (block 384 t384))
  (combine (block 416 t416)
  (block 448 t448)))))
  (combine (combine (combine (block 480 t480)
  (combine (block 512 t512)
  (block 544 t544)))
  (combine (combine (block 576 t576)
  (block 608 t608))
  (combine (block 640 t640)
  (block 672 t672))))
  (combine (combine (combine (block 704 t704)
  (block 736 t736))
  (combine (block 768 t768)
  (block 800 t800)))
  (combine (combine (block 832 t832)
  (block 864 t864))
  (combine (block 896 t896)
  (block 928 t928))))))
end Fto.Shell.K00
