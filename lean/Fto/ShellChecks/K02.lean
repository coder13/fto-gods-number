import Fto.Shell
import Fto.ShellChecks.K00
namespace Fto.Shell.K02
set_option maxHeartbeats 50000000
set_option maxRecDepth 8192
theorem t1920 : part 1920 32 = true := by decide +kernel
theorem t1952 : part 1952 32 = true := by decide +kernel
theorem t1984 : part 1984 32 = true := by decide +kernel
theorem t2016 : part 2016 32 = true := by decide +kernel
theorem t2048 : part 2048 32 = true := by decide +kernel
theorem t2080 : part 2080 32 = true := by decide +kernel
theorem t2112 : part 2112 32 = true := by decide +kernel
theorem t2144 : part 2144 32 = true := by decide +kernel
theorem t2176 : part 2176 32 = true := by decide +kernel
theorem t2208 : part 2208 32 = true := by decide +kernel
theorem t2240 : part 2240 32 = true := by decide +kernel
theorem t2272 : part 2272 32 = true := by decide +kernel
theorem t2304 : part 2304 32 = true := by decide +kernel
theorem t2336 : part 2336 32 = true := by decide +kernel
theorem t2368 : part 2368 32 = true := by decide +kernel
theorem t2400 : part 2400 32 = true := by decide +kernel
theorem t2432 : part 2432 32 = true := by decide +kernel
theorem t2464 : part 2464 32 = true := by decide +kernel
theorem t2496 : part 2496 32 = true := by decide +kernel
theorem t2528 : part 2528 32 = true := by decide +kernel
theorem t2560 : part 2560 32 = true := by decide +kernel
theorem t2592 : part 2592 32 = true := by decide +kernel
theorem t2624 : part 2624 32 = true := by decide +kernel
theorem t2656 : part 2656 32 = true := by decide +kernel
theorem t2688 : part 2688 32 = true := by decide +kernel
theorem t2720 : part 2720 32 = true := by decide +kernel
theorem t2752 : part 2752 32 = true := by decide +kernel
theorem t2784 : part 2784 32 = true := by decide +kernel
theorem t2816 : part 2816 32 = true := by decide +kernel
theorem t2848 : part 2848 32 = true := by decide +kernel
theorem verified : Covered 1920 2880 :=
  (combine (combine (combine (combine (block 1920 t1920)
  (combine (block 1952 t1952)
  (block 1984 t1984)))
  (combine (combine (block 2016 t2016)
  (block 2048 t2048))
  (combine (block 2080 t2080)
  (block 2112 t2112))))
  (combine (combine (combine (block 2144 t2144)
  (block 2176 t2176))
  (combine (block 2208 t2208)
  (block 2240 t2240)))
  (combine (combine (block 2272 t2272)
  (block 2304 t2304))
  (combine (block 2336 t2336)
  (block 2368 t2368)))))
  (combine (combine (combine (block 2400 t2400)
  (combine (block 2432 t2432)
  (block 2464 t2464)))
  (combine (combine (block 2496 t2496)
  (block 2528 t2528))
  (combine (block 2560 t2560)
  (block 2592 t2592))))
  (combine (combine (combine (block 2624 t2624)
  (block 2656 t2656))
  (combine (block 2688 t2688)
  (block 2720 t2720)))
  (combine (combine (block 2752 t2752)
  (block 2784 t2784))
  (combine (block 2816 t2816)
  (block 2848 t2848))))))
end Fto.Shell.K02
