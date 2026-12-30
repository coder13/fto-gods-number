import Fto.CentreCore

namespace Fto.Physical.ProductGraph.CentreGraph
set_option maxHeartbeats 12000000
set_option maxRecDepth 8192

theorem b15 : block 15 = true := by decide +kernel

end Fto.Physical.ProductGraph.CentreGraph
