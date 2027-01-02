import MixedCornerWordsData
namespace Fto.Construct23.MixedCornerWords
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem check40 : (group40.all fun e => decide (valid e)) = true := by decide +kernel
theorem check41 : (group41.all fun e => decide (valid e)) = true := by decide +kernel
end Fto.Construct23.MixedCornerWords
