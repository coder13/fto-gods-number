import Fto.NineLookup
import Fto.NineBuckets

namespace Fto.NineRoutes

theorem checked : NineTest.Complete db :=
  complete NineBuckets.buckets NineBuckets.length

end Fto.NineRoutes
