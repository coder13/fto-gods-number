import Fto.CentreCore

namespace Fto.Physical.ProductGraph.CentreGraph
set_option maxHeartbeats 12000000
set_option maxRecDepth 8192

theorem b16 : block 16 = true := by decide +kernel

end Fto.Physical.ProductGraph.CentreGraph
