import Fto.PairedCensus
import Fto.MixedVerified
import Fto.RouteAction
import Fto.Slot31
import Fto.Fast31
import Fto.DeepTable
import Fto.Trapezoid
import Fto.Run32
import Fto.RepairFrontier
import Fto.MixedJoin
import Fto.ShortPaired
import Fto.DeepRows
import Fto.ExtendedFinish
import Fto.FourteenTail
import Fto.DeepUniform
import Fto.MixedCensus
import Fto.NonzeroCensus
import Fto.ClippedRanks
import Fto.FastMixed
import Fto.BitPhysical
import Fto.BitDownhill
import Fto.MixedCheck
import Fto.LongPaired
import Fto.LongTail
import Fto.SecondCensus
import Fto.SecondList
import Fto.Reduced32
import Fto.SkipZero
import Fto.Downhill
import Fto.ElevenGraph
import Fto.ResidualGraph
import Fto.ProductGraph
import Fto.CornerOrder
import Fto.FastAnchor
import Fto.CombinedSource
import Fto.Grouped
import Fto.GroupedSieve
import Fto.ScanFibre
import Fto.CheckedFibre
import Fto.Flexible
import Fto.PointTrial
import Fto.Pointwise
import Fto.FlexibleLimit
import Fto.StickerBridge
import Fto.SingleSide
import Fto.Captured
import Fto.AllShapes
import Fto.DuoCensus
import Fto.Refinement
import Fto.Transposed
import Fto.LongList
import Fto.Uniform
import Fto.Spatial
import Fto.ThirteenClosure
import Fto.Mixed
import Fto.Fold
import Fto.ReturnComplete
import Fto.ExtendedRoutes
import Fto.LongFamily
import Fto.EntranceStep
import Fto.SharedRoutes
import Fto.NineComplete
import Fto.NineTest
import Fto.NineGenerators
import Fto.SmallNine
import Fto.ThirteenBase
import Fto.ReturnCensus
import Fto.ReturnBase
import Fto.RemainingBound
import Fto.ReturnShort
import Fto.PairNine
import Fto.CompletedKeys
import Fto.Thin9
import Fto.TripleFinishes
import Fto.TwinFinishes
import Fto.MarkedCount
import Fto.FastCount
import Fto.SparseFinishes
import Fto.NativeFinishes
import Fto.FamilyJoined
import Fto.DeepOptimal
import Fto.Twenty
import Fto.ManyRoutes
import Fto.ColourKeys
import Fto.Joined
import Fto.Residual
import Fto.BaseCover
import Fto.Certified31
import Fto.Canonical
import Fto.Mass
import Fto.Sliced
import Fto.Slots
import Fto.Deepest
import Fto.Multi
import Fto.Coverage
import Fto.HA
import Fto.Pair
import Fto.Finish
import Fto.Reduction
import Fto.Counting
import Fto.Exceptions

namespace Fto
/-- The explicit 26-move certificates discharge the direct branch once
the computational comparison with the simultaneous depth-11 set is supplied.
The final premise (22 moves) is the main unsolved search problem. -/
theorem conditional32 (a : Atlas)
    (hl : a.lifts) (hd : a.descent) (hc : a.filterOK)
    (identified : ∀ s, legal s → a.exceptional s → Orbit.From Replay.representative s)
    (base : a.finish (fun _ => True) 23)
    (improvement : a.finish Atlas.chosen 22) : upper 32 :=
  a.reduce32 hl hd hc
    (fun s hs he => weaken (Replay.exceptions s (identified s hs he)) (by decide))
    base improvement
end Fto

#print axioms Fto.undo_step
#print axioms Fto.triple_step
#print axioms Fto.Selection.minimumWeight
#print axioms Fto.Selection.minimumCount
#print axioms Fto.Atlas.route
#print axioms Fto.Replay.exceptions
#print axioms Fto.Counting.residual
#print axioms Fto.conditional32

/-- The native four-move displacement covers every A shift by two balls
of radius nine. In particular two 13-move anchors suffice for a 22 finish. -/
theorem Fto.bridge (s : Fto.State) {n : Nat} (hs : Fto.within s n)
    (ht : Fto.within (Fto.run s [0,10,9,0]) n) (w : List Fto.Algebra.Shift) :
    Fto.within (Fto.run s (w.map Fto.Algebra.move)) (n+9) :=
  Fto.Pair.twoWitnesses Fto.HA.valid s hs ht w

#print axioms Fto.HA.oneAnchor
#print axioms Fto.HA.sparseAnchor
#print axioms Fto.HA.twoAnchors
#print axioms Fto.Finish.reduce32
#print axioms Fto.bridge

#print axioms Fto.Coverage.Cursor.orbit
#print axioms Fto.Coverage.Cursor.eleven
#print axioms Fto.Coverage.Cursor.twoTwelves

#print axioms Fto.Multi.masked
#print axioms Fto.Multi.orbit
#print axioms Fto.Multi.threeAnchors

#print axioms Fto.Counting.refined
#print axioms Fto.Deepest.lift
#print axioms Fto.Deepest.extra

#print axioms Fto.Projection.eightyOne
#print axioms Fto.Projection.Matches.lifts
#print axioms Fto.Direct.reduction
#print axioms Fto.Direct.checked
#print axioms Fto.Slots.reduce32

#print axioms Fto.Sliced.sound

#print axioms Fto.Mass.fractional
#print axioms Fto.Mass.incidence

#print axioms Fto.Symmetry.orbit_iff
#print axioms Fto.Symmetry.distinct
#print axioms Fto.Canonical.exactly48
#print axioms Fto.Canonical.orbit_iff
#print axioms Fto.Certified.size
#print axioms Fto.Certified.direct31
#print axioms Fto.Certified.solved31
#print axioms Fto.Certified.images
#print axioms Fto.Certified.tenLabels

#print axioms Fto.Fibre.table
#print axioms Fto.Fibre.verified
#print axioms Fto.Fibre.complete
#print axioms Fto.Fibre.allCorners
#print axioms Fto.Fibre.ten

#print axioms Fto.Selection.residualWeight
#print axioms Fto.Selection.residualCount

#print axioms Fto.OneSide.filter
#print axioms Fto.Join.verified
#print axioms Fto.Join.exceptions
#print axioms Fto.Join.reduce32

#print axioms Fto.RawOrbit.lift
#print axioms Fto.Physical.reduce32
#print axioms Fto.Physical.eachCorner
#print axioms Fto.Physical.counts
#print axioms Fto.Physical.strip
#print axioms Fto.Physical.normalized
#print axioms Fto.Physical.offsets
#print axioms Fto.Physical.coverByMasks
#print axioms Fto.Physical.key32

#print axioms Fto.Mass.deepIncidence
#print axioms Fto.ManyRoutes.direct
#print axioms Fto.ManyRoutes.incidence

#print axioms Fto.Fibre.directCount
#print axioms Fto.Fibre.directTwenty

#print axioms Fto.Selection.Deep.reflectOffsets
#print axioms Fto.Selection.Deep.comparison
#print axioms Fto.Selection.Deep.residualOffsets
#print axioms Fto.Selection.Deep.residualWeight
#print axioms Fto.Selection.Deep.residualCount

#print axioms Fto.Fibre.combinedCount
#print axioms Fto.Fibre.directAll
#print axioms Fto.Physical.Family.correspondence
#print axioms Fto.Physical.Family.verifiedJoin
#print axioms Fto.Physical.Family.joined32

#print axioms Fto.Physical.KeyBatch.count
#print axioms Fto.Physical.KeyBatch.allShifts
#print axioms Fto.Physical.KeyBatch.census
#print axioms Fto.Physical.KeyBatch.native32

#print axioms Fto.Physical.KeyBatch.Sparse.noDuplicates
#print axioms Fto.Physical.KeyBatch.Sparse.tailCount
#print axioms Fto.Physical.KeyBatch.Sparse.exceptions
#print axioms Fto.Physical.KeyBatch.Sparse.sparse32

#print axioms Fto.Relative13.twoAnchors
#print axioms Fto.Relative13.count

#print axioms Fto.Physical.KeyBatch.Sparse.marked
#print axioms Fto.Physical.KeyBatch.Sparse.markedCount
#print axioms Fto.Physical.KeyBatch.Sparse.unmarkedBound
#print axioms Fto.Physical.KeyBatch.Sparse.twin32

#print axioms Fto.Relative13.lookupOK
#print axioms Fto.Physical.KeyBatch.Sparse.covered
#print axioms Fto.Physical.KeyBatch.Sparse.totalMarked
#print axioms Fto.Physical.KeyBatch.Sparse.outstanding
#print axioms Fto.Physical.KeyBatch.Sparse.triple32

#print axioms Fto.Thin9.tailSize
#print axioms Fto.Thin9.sparse

#print axioms Fto.Physical.KeyBatch.Sparse.allLast
#print axioms Fto.Physical.KeyBatch.Union.disjoint
#print axioms Fto.Physical.KeyBatch.Union.nodup
#print axioms Fto.Physical.KeyBatch.Union.census
#print axioms Fto.Physical.KeyBatch.Union.reduce32

#print axioms Fto.PairNine.threeAnchors
#print axioms Fto.Physical.KeyBatch.ReturnShort.distinctKeys
#print axioms Fto.Physical.KeyBatch.ReturnShort.everyShift
#print axioms Fto.Physical.KeyBatch.ReturnShort.reduce32

#print axioms Fto.Physical.KeyBatch.elevenBound
#print axioms Fto.Physical.KeyBatch.Union.exceptionBound

#print axioms Fto.Physical.KeyBatch.ManyMerge.noDuplicates
#print axioms Fto.Physical.KeyBatch.ReturnUnion.throughTwelve
#print axioms Fto.Physical.KeyBatch.ReturnUnion.reachedSize
#print axioms Fto.Physical.KeyBatch.ReturnUnion.primaryCoverage
#print axioms Fto.Physical.KeyBatch.ReturnUnion.firstCensus
#print axioms Fto.Physical.KeyBatch.ReturnUnion.firstBound

#print axioms Fto.Physical.KeyBatch.ReturnUnion.newCount
#print axioms Fto.Physical.KeyBatch.ReturnUnion.outstanding
#print axioms Fto.Physical.KeyBatch.ReturnUnion.census
#print axioms Fto.Physical.KeyBatch.ReturnUnion.exceptionBound
#print axioms Fto.Physical.KeyBatch.ReturnUnion.reduce32

#print axioms Fto.PairOrbit.complete
#print axioms Fto.SmallNine.complete
#print axioms Fto.SmallNine.pullback
#print axioms Fto.Physical.KeyBatch.Thirteen.anyTail
#print axioms Fto.Physical.KeyBatch.Thirteen.exceptionBound

#print axioms Fto.NineIndex.covers
#print axioms Fto.NineIndex.hc
#print axioms Fto.NineIndex.hd
#print axioms Fto.NineMotion.symGood
#print axioms Fto.NineTest.finish

#print axioms Fto.NineRoutes.checked

#print axioms Fto.SharedRoutes.finish22
#print axioms Fto.SharedRoutes.start32
#print axioms Fto.SharedRoutes.via

#print axioms Fto.Physical.Family.missing_of_one
#print axioms Fto.Physical.Family.one32
#print axioms Fto.ManyRoutes.fromShared
#print axioms Fto.ManyRoutes.beyond
#print axioms Fto.Physical.KeyBatch.sixteenBound
#print axioms Fto.Physical.KeyBatch.LongFamily.page
#print axioms Fto.Physical.KeyBatch.LongFamily.remainingBound
#print axioms Fto.Physical.KeyBatch.LongFamily.reduce32
#print axioms Fto.Physical.KeyBatch.ReturnUnion.completeCensus
#print axioms Fto.Physical.KeyBatch.ReturnUnion.remainingBound
#print axioms Fto.Physical.KeyBatch.ReturnUnion.complete32
#print axioms Fto.Fold.expand
#print axioms Fto.Mixed.residual32
#print axioms Fto.Mixed.hit
#print axioms Fto.Mixed.mixed
#print axioms Fto.Mixed.reduce32
#print axioms Fto.Physical.KeyBatch.Thirteen.census
#print axioms Fto.Physical.KeyBatch.Thirteen.remainingBound
#print axioms Fto.Physical.KeyBatch.Thirteen.complete32
#print axioms Fto.Spatial.routing
#print axioms Fto.Spatial.packedCover
#print axioms Fto.Spatial.mixed32
#print axioms Fto.Physical.Uniform.escape
#print axioms Fto.Physical.Uniform.uniform32
#print axioms Fto.Physical.KeyBatch.LongFamily.census
#print axioms Fto.Physical.KeyBatch.LongFamily.exceptions
#print axioms Fto.Physical.Transposed.words32
#print axioms Fto.Physical.Transposed.uniform32
#print axioms Fto.Physical.Refinement.fromDatabase
#print axioms Fto.Physical.Refinement.refined32
#print axioms Fto.Physical.KeyBatch.DuoCensus.verifiedCensus
#print axioms Fto.Physical.KeyBatch.DuoCensus.verifiedBound
#print axioms Fto.Physical.KeyBatch.DuoCensus.complete32
#print axioms Fto.Physical.AllShapes.gpu32
#print axioms Fto.Physical.AllShapes.refined32
#print axioms Fto.Physical.Captured.ofScan
#print axioms Fto.Physical.Captured.refined32
#print axioms Fto.Physical.Captured.uniformRefined32
#print axioms Fto.Physical.SingleSide.joined32
#print axioms Fto.Physical.SingleSide.ofStarts
#print axioms Fto.Physical.Grouped.eightCount
#print axioms Fto.Physical.GroupedSieve.layout
#print axioms Fto.Physical.GroupedSieve.preserved
#print axioms Fto.Physical.GroupedSieve.count
#print axioms Fto.Physical.GroupedSieve.atMost
#print axioms Fto.Physical.GroupedSieve.empty
#print axioms Fto.Physical.BuildScatter.fromOrbit
#print axioms Fto.Physical.ScanFibre.short
#print axioms Fto.Physical.ScanFibre.empty
#print axioms Fto.Physical.ScanFibre.allShapes
#print axioms Fto.StickerBridge.framed_solution
#print axioms Fto.StickerBridge.upper_iff
#print axioms Fto.StickerBridge.phase_transfer
#print axioms Fto.Physical.ProductGraph.BitDownhill.rowTransfer
#print axioms Fto.Physical.CheckedFibre.maskSound
#print axioms Fto.Physical.CheckedFibre.sound
#print axioms Fto.Physical.CheckedFibre.finish
#print axioms Fto.Multi.routeAt
#print axioms Fto.Physical.CheckedFibre.flexibleFinish
#print axioms Fto.Sliced.PointTrial.laneCount
#print axioms Fto.Sliced.PointTrial.certificates
#print axioms Fto.Sliced.Pointwise.laneCount
#print axioms Fto.Sliced.Pointwise.certificates
#print axioms Fto.Sliced.FlexibleWords.laneCount
#print axioms Fto.Sliced.FlexibleWords.certificates
#print axioms Fto.Sliced.FlexibleWords.shorter
#print axioms Fto.Physical.Grouped.ofGroupedScan
#print axioms Fto.Physical.CornerOrder.eightCount
#print axioms Fto.Physical.KeyBatch.MultiAnchor.finish
#print axioms Fto.Physical.KeyBatch.FastAnchor.verifiedRoutes
#print axioms Fto.Physical.KeyBatch.Combined.solved
#print axioms Fto.Physical.ProductGraph.checked
#print axioms Fto.Physical.ProductGraph.Eleven.eleven
#print axioms Fto.Physical.ResidualGraph.reduce32
#print axioms Fto.Physical.ProductGraph.EdgeCodec.checked
#print axioms Fto.Physical.ProductGraph.CentreGraph.checked
#print axioms Fto.Physical.ProductGraph.SeedGraph.hit
#print axioms Fto.Join.JRare.verified
#print axioms Fto.Physical.Family.rare_second_of_act
#print axioms Fto.Physical.ProductGraph.rareAgreement
#print axioms Fto.Physical.ProductGraph.complete
#print axioms Fto.Physical.ProductGraph.downhill32
#print axioms Fto.Physical.ProductGraph.skipZero32
#print axioms Fto.Physical.KeyBatch.NonzeroKeys.outside
#print axioms Fto.Physical.KeyBatch.Tail23.close
#print axioms Fto.Physical.KeyBatch.Finish26.tailBound
#print axioms Fto.Physical.KeyBatch.Finish26.reduced32
#print axioms Fto.Physical.KeyBatch.Second23.covered
#print axioms Fto.Physical.KeyBatch.Extended23.census
#print axioms Fto.Physical.KeyBatch.Extended23.outstanding
#print axioms Fto.Physical.KeyBatch.Extended23.finish32
#print axioms Fto.Physical.KeyBatch.LongTail.reduce
#print axioms Fto.Physical.KeyBatch.LongPaired.covered
#print axioms Fto.Physical.KeyBatch.Mixed.allShifts
#print axioms Fto.BitRoute.source_lt
#print axioms Fto.Physical.ProductGraph.BitDownhill.downhill
#print axioms Fto.Physical.ProductGraph.BitDownhill.physical
#print axioms Fto.Physical.ProductGraph.BitDownhill.combined_verified
#print axioms Fto.Physical.ProductGraph.BitDownhill.finish
#print axioms Fto.Physical.KeyBatch.FastMixed.allShifts
#print axioms Fto.Physical.KeyBatch.MixedCensus.solved
#print axioms Fto.Physical.KeyBatch.NonzeroCensus.join
#print axioms Fto.Physical.DeepUniform.captured
#print axioms Fto.Physical.DeepUniform.fibre32
#print axioms Fto.Physical.DeepUniform.empty32
#print axioms Fto.Physical.KeyBatch.FourteenTail.anyTail
#print axioms Fto.Physical.KeyBatch.FourteenTail.tailBound
#print axioms Fto.Physical.KeyBatch.FourteenTail.listed
#print axioms Fto.Physical.KeyBatch.FourteenTail.allShifts
#print axioms Fto.Physical.KeyBatch.ExtendedFinish.Layer.bounds
#print axioms Fto.Physical.KeyBatch.ExtendedFinish.base
#print axioms Fto.Physical.KeyBatch.ExtendedFinish.finish
#print axioms Fto.Physical.KeyBatch.ShortPaired.census
#print axioms Fto.Physical.KeyBatch.ShortPaired.nonzero
#print axioms Fto.Physical.KeyBatch.ShortPaired.tailBound
#print axioms Fto.Physical.KeyBatch.ShortPaired.close
#print axioms Fto.Physical.ProductGraph.BitDownhill.mask32
#print axioms Fto.Physical.KeyBatch.MixedJoin.allSolved
#print axioms Fto.Physical.KeyBatch.MixedJoin.allTails
#print axioms Fto.Physical.Trapezoid.partition
#print axioms Fto.Physical.Trapezoid.monochrome
#print axioms Fto.Physical.Trapezoid.geometry
#print axioms Fto.Physical.Trapezoid.seeds
#print axioms Fto.Physical.Trapezoid.domain
#print axioms Fto.Physical.Trapezoid.base
#print axioms Fto.Physical.Trapezoid.census32
#print axioms Fto.Physical.Run32.upper32
#print axioms Fto.Physical.RareJoin.both29
#print axioms Fto.Physical.RareJoin.nearby
#print axioms Fto.Physical.RepairFrontier.refine
#print axioms Fto.Physical.RepairFrontier.reduce
#print axioms Fto.Sliced.CensusPoints.certificates
#print axioms Fto.Sliced.CensusPoints.laneCount
#print axioms Fto.Physical.Trapezoid.finish
#print axioms Fto.Physical.Frames.legalFrame
#print axioms Fto.Physical.DeepShort.database32
#print axioms Fto.Physical.DeepUniform.CornerSpan.complete
#print axioms Fto.Physical.DeepUniform.CornerSpan.decode
#print axioms Fto.Physical.DeepUniform.CornerSpan.scatter
#print axioms Fto.Physical.DeepUniform.CornerSpan.short32
#print axioms Fto.Physical.RouteAction.identifies
#print axioms Fto.Physical.RouteAction.realizes
#print axioms Fto.Physical.RouteAction.entrance
#print axioms Fto.Physical.RouteData.Slot31.allRoutes
#print axioms Fto.Physical.RouteClass.normalize
#print axioms Fto.Physical.RouteClass.enters
#print axioms Fto.Physical.RouteClass.Slot31.allRoutes

theorem Fto.Physical.sameEntrancePlan :
    Fto.Physical.RouteData.Slot31.plan = Fto.Physical.RouteClass.Slot31.plan ∧
    Fto.Physical.RouteData.Slot31.labels = Fto.Physical.RouteClass.labels := ⟨rfl,rfl⟩
#print axioms Fto.Physical.sameEntrancePlan
#print axioms Fto.Physical.KeyBatch.PairedCensus.allSolved
#print axioms Fto.Physical.KeyBatch.PairedCensus.outside
#print axioms Fto.Physical.KeyBatch.PairedCensus.allTails
#print axioms Fto.Physical.KeyBatch.PairedCensus.finish
#print axioms Fto.Physical.KeyBatch.MixedVerified.allSolved
#print axioms Fto.Physical.KeyBatch.MixedVerified.allTails
#print axioms Fto.Physical.KeyBatch.MixedVerified.finish
