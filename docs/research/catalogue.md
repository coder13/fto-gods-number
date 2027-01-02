# Research catalogue

[Start here](README.md) · [Decisions](experiments.md) · [Open work](open.md) · [Replay](verify.md)

This index lists the tracked Markdown reports, including historical checkpoints. Search by title or filename. The decision register records which conclusions still hold.

Regenerate with `python3 docs/research/catalogue.py` after staging reports.

- [Orientation and decisions](#topic-1) (9)
- [Benchmark snapshots and research notes](#topic-2) (6)
- [Candidate selection and pilot searches](#topic-3) (2)
- [Centre fibres, boundary decisions and bypasses](#topic-4) (44)
- [Checkerboard families and shared endings](#topic-5) (48)
- [Constructions for 23](#topic-6) (140)
- [Corner coverage pilots](#topic-7) (22)
- [Global search · centres and slices](#topic-8) (17)
- [Global search · counting restrictions](#topic-9) (9)
- [Global search · joins, routes and transfers](#topic-10) (131)
- [Implementation guides and earlier workflows](#topic-11) (16)
- [Independent review and follow-ups](#topic-12) (14)
- [Lower bounds, models and native search](#topic-13) (28)
- [Original proposals](#topic-14) (3)
- [Proof of distance 23](#topic-15) (3)
- [Recorded experiments and replay notes](#topic-16) (51)
- [Repeated edges and overlap](#topic-17) (39)
- [Search history and timing](#topic-18) (2)
- [Six-axis and six-run constructions](#topic-19) (16)
- [Two-run coverage and uniform transfers](#topic-20) (1)
- [Upper bounds and shorter catalogues](#topic-21) (23)

<a id="topic-1"></a>

## Orientation and decisions

- [Agent notes for regular FTO](../../agents.md) · `agents.md`
- [Running the research without bulk datasets](../../docs/research/data.md) · `docs/research/data.md`
- [What we tried](../../docs/research/experiments.md) · `docs/research/experiments.md`
- [Open problems and deciding experiments](../../docs/research/open.md) · `docs/research/open.md`
- [Research guide](../../docs/research/README.md) · `docs/research/README.md`
- [Verify the research](../../docs/research/verify.md) · `docs/research/verify.md`
- [Machine-checked part of the FTO search](../../lean/README.md) · `lean/README.md`
- [How many turns does the Face-Turning Octahedron need?](../../README.md) · `README.md`
- [Full FTO God's-Number Foundation Spec](../../spec.md) · `spec.md`

<a id="topic-2"></a>

## Benchmark snapshots and research notes

- [A40 sustained benchmark and full-proof estimate](../../docs/research-evidence/a40-sustained-report.md) · `docs/research-evidence/a40-sustained-report.md`
- [CPU benchmark of symmetry-reduced family coverage](../../docs/research-evidence/cpu-family-report.md) · `docs/research-evidence/cpu-family-report.md`
- [Two regular FTO positions at distance 23](../../docs/research-evidence/fto-23-exclusion.md) · `docs/research-evidence/fto-23-exclusion.md`
- [Overnight symmetry-reduced coverage assessment](../../docs/research-evidence/overnight-2027-01-02.md) · `docs/research-evidence/overnight-2027-01-02.md`
- [FTO research map — negative and limiting results](../../docs/research-evidence/research-map-negative-results.md) · `docs/research-evidence/research-map-negative-results.md`
- [How much does reserving the final two turns buy on FTO?](../../docs/research-evidence/two-turn-volume-report.md) · `docs/research-evidence/two-turn-volume-report.md`

<a id="topic-3"></a>

## Candidate selection and pilot searches

- [Do hard upper-bound cases lead to optimal 24-turn FTO positions?](../../lower/candidates/FTO-24-pilot.md) · `lower/candidates/FTO-24-pilot.md`
- [Faster searches for a 24-turn candidate](../../lower/candidates/FTO-optimization.md) · `lower/candidates/FTO-optimization.md`

<a id="topic-4"></a>

## Centre fibres, boundary decisions and bypasses

- [Capacity of a short alternating suffix](../../lower/h200/center-fibers-audit/ALTERNATING_SUFFIX_CAPACITY.md) · `lower/h200/center-fibers-audit/ALTERNATING_SUFFIX_CAPACITY.md`
- [Orbit-filtered anchor capacity](../../lower/h200/center-fibers-audit/ANCHOR_ORBIT_CAPACITY.md) · `lower/h200/center-fibers-audit/ANCHOR_ORBIT_CAPACITY.md`
- [Capacity of all anchors through four moves](../../lower/h200/center-fibers-audit/ANCHOR_RADIUS_CAPACITY.md) · `lower/h200/center-fibers-audit/ANCHOR_RADIUS_CAPACITY.md`
- [Edge orbits in the benchmark slice](../../lower/h200/center-fibers-audit/BENCHMARK_EDGE_ORBITS.md) · `lower/h200/center-fibers-audit/BENCHMARK_EDGE_ORBITS.md`
- [Body-preserving corner loops](../../lower/h200/center-fibers-audit/BODY_PRESERVING_CORNER_LOOPS.md) · `lower/h200/center-fibers-audit/BODY_PRESERVING_CORNER_LOOPS.md`
- [The revised exception gate](../../lower/h200/center-fibers-audit/boundary-b/JOINT_EXCEPTIONS.md) · `lower/h200/center-fibers-audit/boundary-b/JOINT_EXCEPTIONS.md`
- [Boundary B decision](../../lower/h200/center-fibers-audit/boundary-b/README.md) · `lower/h200/center-fibers-audit/boundary-b/README.md`
- [Boundary 1 unrestricted 21-turn decision](../../lower/h200/center-fibers-audit/boundary1/README.md) · `lower/h200/center-fibers-audit/boundary1/README.md`
- [Checkerboard edge relations](../../lower/h200/center-fibers-audit/CHECKERBOARD_EDGE_RELATIONS.md) · `lower/h200/center-fibers-audit/CHECKERBOARD_EDGE_RELATIONS.md`
- [Compiling entry replacements into center conditions](../../lower/h200/center-fibers-audit/COMPILED_ENTRY_RULES.md) · `lower/h200/center-fibers-audit/COMPILED_ENTRY_RULES.md`
- [B03 single-orbit bypass certificate](../../lower/h200/center-fibers-audit/coordinator-b03-patch/README.md) · `lower/h200/center-fibers-audit/coordinator-b03-patch/README.md`
- [Capacity of routes through a solved body](../../lower/h200/center-fibers-audit/CORNER_ROUTE_CAPACITY.md) · `lower/h200/center-fibers-audit/CORNER_ROUTE_CAPACITY.md`
- [Costed corner correction](../../lower/h200/center-fibers-audit/CORNERS.md) · `lower/h200/center-fibers-audit/CORNERS.md`
- [Local price constraints on eight through eleven runs](../../lower/h200/center-fibers-audit/edge-run-graph/CANONICAL_RUN_BOUND.md) · `lower/h200/center-fibers-audit/edge-run-graph/CANONICAL_RUN_BOUND.md`
- [Cost-coupled triples for twelve or more runs](../../lower/h200/center-fibers-audit/edge-run-graph/PRICED_TRIPLES.md) · `lower/h200/center-fibers-audit/edge-run-graph/PRICED_TRIPLES.md`
- [Exact edge-only checkerboard run distances](../../lower/h200/center-fibers-audit/edge-run-graph/README.md) · `lower/h200/center-fibers-audit/edge-run-graph/README.md`
- [Full-state residual test for the endpoint cut](../../lower/h200/center-fibers-audit/edge-run-graph/RESIDUAL_TEST.md) · `lower/h200/center-fibers-audit/edge-run-graph/RESIDUAL_TEST.md`
- [Short internal segment for thirteen or more runs](../../lower/h200/center-fibers-audit/edge-run-graph/SHORT_TRIPLE.md) · `lower/h200/center-fibers-audit/edge-run-graph/SHORT_TRIPLE.md`
- [Exact costed coverage of archived entry pairs](../../lower/h200/center-fibers-audit/ENTRY_PAIR_CERTIFICATE.md) · `lower/h200/center-fibers-audit/ENTRY_PAIR_CERTIFICATE.md`
- [Local repair of archived entry pairs](../../lower/h200/center-fibers-audit/ENTRY_REPAIR.md) · `lower/h200/center-fibers-audit/ENTRY_REPAIR.md`
- [Earliest entrance into the solved-body neighborhood](../../lower/h200/center-fibers-audit/FIRST_EXIT_CAPACITY.md) · `lower/h200/center-fibers-audit/FIRST_EXIT_CAPACITY.md`
- [Five-run join shallow control](../../lower/h200/center-fibers-audit/FIVE_RUN_SHALLOW_CONTROL.md) · `lower/h200/center-fibers-audit/FIVE_RUN_SHALLOW_CONTROL.md`
- [Four-run membership on a predeclared body panel](../../lower/h200/center-fibers-audit/FOUR_RUN_BODY_PANEL.md) · `lower/h200/center-fibers-audit/FOUR_RUN_BODY_PANEL.md`
- [Capacity of the fixed full-B access rule](../../lower/h200/center-fibers-audit/FULL_B_ACCESS_CAPACITY.md) · `lower/h200/center-fibers-audit/FULL_B_ACCESS_CAPACITY.md`
- [Costed access to the frozen full-B orbit](../../lower/h200/center-fibers-audit/FULL_B_COSTED_ACCESS.md) · `lower/h200/center-fibers-audit/FULL_B_COSTED_ACCESS.md`
- [Center guard design](../../lower/h200/center-fibers-audit/GUARD_DESIGN.md) · `lower/h200/center-fibers-audit/GUARD_DESIGN.md`
- [Full-state probe of selected guard slices](../../lower/h200/center-fibers-audit/GUARD_FULLSTATE_PROBE.md) · `lower/h200/center-fibers-audit/GUARD_FULLSTATE_PROBE.md`
- [Costed mixed-piece joins](../../lower/h200/center-fibers-audit/MIXED.md) · `lower/h200/center-fibers-audit/MIXED.md`
- [Routes through a body one turn from solved](../../lower/h200/center-fibers-audit/NEAR_BODY_CAPACITY.md) · `lower/h200/center-fibers-audit/NEAR_BODY_CAPACITY.md`
- [Postprocessing the Pi panel](../../lower/h200/center-fibers-audit/PI_POSTPROCESS.md) · `lower/h200/center-fibers-audit/PI_POSTPROCESS.md`
- [Unrestricted witnesses and the five-run boundary](../../lower/h200/center-fibers-audit/PI_RUN_WITNESSES.md) · `lower/h200/center-fibers-audit/PI_RUN_WITNESSES.md`
- [Two-choice portfolio pullback audit](../../lower/h200/center-fibers-audit/PORTFOLIO_PULLBACK.md) · `lower/h200/center-fibers-audit/PORTFOLIO_PULLBACK.md`
- [Center-first two-phase capacity experiment](../../lower/h200/center-fibers-audit/README.md) · `lower/h200/center-fibers-audit/README.md`
- [Reverse-order anchor capacity](../../lower/h200/center-fibers-audit/REVERSE_ANCHOR_CAPACITY.md) · `lower/h200/center-fibers-audit/REVERSE_ANCHOR_CAPACITY.md`
- [Run-price profiles](../../lower/h200/center-fibers-audit/RUN_PRICE_PROFILES.md) · `lower/h200/center-fibers-audit/RUN_PRICE_PROFILES.md`
- [Capacity of charged extensions of the slice-six fiber](../../lower/h200/center-fibers-audit/SEED_EXTENSION_CAPACITY.md) · `lower/h200/center-fibers-audit/SEED_EXTENSION_CAPACITY.md`
- [Checkerboard blocks intersecting selected slices](../../lower/h200/center-fibers-audit/SELECTED_BLOCK_CENSUS.md) · `lower/h200/center-fibers-audit/SELECTED_BLOCK_CENSUS.md`
- [Short anchors for the interleaved certificate](../../lower/h200/center-fibers-audit/SHORT_ANCHOR_SURVEY.md) · `lower/h200/center-fibers-audit/SHORT_ANCHOR_SURVEY.md`
- [Exhaustive short body-preserving suffixes](../../lower/h200/center-fibers-audit/SHORT_BODY_SUFFIXES.md) · `lower/h200/center-fibers-audit/SHORT_BODY_SUFFIXES.md`
- [Costed center corrections with fixed corners and edges](../../lower/h200/center-fibers-audit/side-center-cycles/README.md) · `lower/h200/center-fibers-audit/side-center-cycles/README.md`
- [Short excursions through the opposite selected side](../../lower/h200/center-fibers-audit/side-excursions/README.md) · `lower/h200/center-fibers-audit/side-excursions/README.md`
- [Short loops that preserve a literal side](../../lower/h200/center-fibers-audit/side-loop-obstruction/README.md) · `lower/h200/center-fibers-audit/side-loop-obstruction/README.md`
- [Limits of single-piece-class finishing stages](../../lower/h200/center-fibers-audit/SUFFIX_LIMITS.md) · `lower/h200/center-fibers-audit/SUFFIX_LIMITS.md`
- [Capacity of a bounded-anchor checkerboard forest](../../lower/h200/center-fibers-audit/VARIABLE_B_FOREST_CAPACITY.md) · `lower/h200/center-fibers-audit/VARIABLE_B_FOREST_CAPACITY.md`

<a id="topic-5"></a>

## Checkerboard families and shared endings

- [What a family covers](../../lower/h200/FAMILY_SCALE.md) · `lower/h200/FAMILY_SCALE.md`
- [Searching many FTO families together](../../lower/h200/family_wave.md) · `lower/h200/family_wave.md`
- [Sharing the checkerboard calculation across the archive](../../lower/h200/family_wave_atlas.md) · `lower/h200/family_wave_atlas.md`
- [Rejecting whole checkerboard blocks with a few corner assignments](../../lower/h200/family_wave_ball.md) · `lower/h200/family_wave_ball.md`
- [Sharing a suffix search across 663 FTO families](../../lower/h200/family_wave_batch.md) · `lower/h200/family_wave_batch.md`
- [Whole-body scramble substitution](../../lower/h200/family_wave_body_splice.md) · `lower/h200/family_wave_body_splice.md`
- [Checking 576 centre colourings in one FTO search](../../lower/h200/family_wave_colour.md) · `lower/h200/family_wave_colour.md`
- [Shortening a finish when centre colours agree](../../lower/h200/family_wave_dual.md) · `lower/h200/family_wave_dual.md`
- [Checkerboard-run edge projection](../../lower/h200/family_wave_edge_runs.md) · `lower/h200/family_wave_edge_runs.md`
- [Sharing the first thirteen turns across sixteen continuations](../../lower/h200/family_wave_fan.md) · `lower/h200/family_wave_fan.md`
- [Shorter entries into checkerboard blocks](../../lower/h200/family_wave_fold.md) · `lower/h200/family_wave_fold.md`
- [Searching 8,870,400 FTO families together](../../lower/h200/family_wave_free.md) · `lower/h200/family_wave_free.md`
- [Full-site overlap recount](../../lower/h200/family_wave_full_key_v2.md) · `lower/h200/family_wave_full_key_v2.md`
- [Can a set of routes finish a family?](../../lower/h200/family_wave_gate.md) · `lower/h200/family_wave_gate.md`
- [Bounded inverse-ball experiment](../../lower/h200/family_wave_inverse_ball.md) · `lower/h200/family_wave_inverse_ball.md`
- [Sharing FTO meeting points across families](../../lower/h200/family_wave_many.md) · `lower/h200/family_wave_many.md`
- [Mixed-edge checkerboard entries](../../lower/h200/family_wave_mixed.md) · `lower/h200/family_wave_mixed.md`
- [Source-aligned mixed-edge experiment](../../lower/h200/family_wave_mixed_aligned.md) · `lower/h200/family_wave_mixed_aligned.md`
- [Physical permutation replay experiment](../../lower/h200/family_wave_mixed_audit_fast.md) · `lower/h200/family_wave_mixed_audit_fast.md`
- [Transported corner criterion](../../lower/h200/family_wave_mixed_corner.md) · `lower/h200/family_wave_mixed_corner.md`
- [Joint A/B coverage and one-turn source propagation](../../lower/h200/family_wave_mixed_cross_panel.md) · `lower/h200/family_wave_mixed_cross_panel.md`
- [Cross-side unions in a common corner frame](../../lower/h200/family_wave_mixed_cross_union.md) · `lower/h200/family_wave_mixed_cross_union.md`
- [Depth-aware mixed-entry selection](../../lower/h200/family_wave_mixed_holdout.md) · `lower/h200/family_wave_mixed_holdout.md`
- [Intersection of A and B checkerboard blocks](../../lower/h200/family_wave_mixed_incidence.md) · `lower/h200/family_wave_mixed_incidence.md`
- [Interleaving turns to find mixed-edge matches](../../lower/h200/family_wave_mixed_interleaved.md) · `lower/h200/family_wave_mixed_interleaved.md`
- [Inverting verified scrambles and propagating their coverage](../../lower/h200/family_wave_mixed_inverse.md) · `lower/h200/family_wave_mixed_inverse.md`
- [Filtering same-scramble mixed pairs](../../lower/h200/family_wave_mixed_local_filtered.md) · `lower/h200/family_wave_mixed_local_filtered.md`
- [Corrected conditional overlap with B-centre grouping](../../lower/h200/family_wave_mixed_monotone.md) · `lower/h200/family_wave_mixed_monotone.md`
- [Overlap with conditional-centre search](../../lower/h200/family_wave_mixed_overlap.md) · `lower/h200/family_wave_mixed_overlap.md`
- [Testing mixed-edge matches on real entries](../../lower/h200/family_wave_mixed_sample.md) · `lower/h200/family_wave_mixed_sample.md`
- [Scaling the interleaved held-out test](../../lower/h200/family_wave_mixed_scale.md) · `lower/h200/family_wave_mixed_scale.md`
- [Edge restriction on A-only extensions](../../lower/h200/family_wave_mixed_structure.md) · `lower/h200/family_wave_mixed_structure.md`
- [Recovering FTO positions from an unnamed template](../../lower/h200/family_wave_names.md) · `lower/h200/family_wave_names.md`
- [Testing two checkerboard entries across every centre colouring](../../lower/h200/family_wave_offsets.md) · `lower/h200/family_wave_offsets.md`
- [Paired A/B blocks and symmetry overlap](../../lower/h200/family_wave_paired_symmetry.md) · `lower/h200/family_wave_paired_symmetry.md`
- [Replaying both FTO models on the GPU](../../lower/h200/family_wave_pipe.md) · `lower/h200/family_wave_pipe.md`
- [Searching many families through a shared centre pattern](../../lower/h200/family_wave_product.md) · `lower/h200/family_wave_product.md`
- [Bounded body-projection join](../../lower/h200/family_wave_projected_join.md) · `lower/h200/family_wave_projected_join.md`
- [Reusing short FTO solutions across families](../../lower/h200/family_wave_reach.md) · `lower/h200/family_wave_reach.md`
- [Frozen target-region ingest](../../lower/h200/family_wave_region_ingest.md) · `lower/h200/family_wave_region_ingest.md`
- [Moving solutions between corner assignments](../../lower/h200/family_wave_rewrite.md) · `lower/h200/family_wave_rewrite.md`
- [Reusing verified scrambles](../../lower/h200/family_wave_scramble_reuse.md) · `lower/h200/family_wave_scramble_reuse.md`
- [Why retain more than one solution per corner?](../../lower/h200/family_wave_seams.md) · `lower/h200/family_wave_seams.md`
- [Finding shared corner requests without reading the answers](../../lower/h200/family_wave_shared.md) · `lower/h200/family_wave_shared.md`
- [Combining checkerboard finishes on the same edge arrangement](../../lower/h200/family_wave_slice.md) · `lower/h200/family_wave_slice.md`
- [Composing scramble generation actions](../../lower/h200/family_wave_stream.md) · `lower/h200/family_wave_stream.md`
- [One ending table for eight continuations](../../lower/h200/family_wave_strip.md) · `lower/h200/family_wave_strip.md`
- [Target-owned streaming experiment](../../lower/h200/family_wave_target_stream.md) · `lower/h200/family_wave_target_stream.md`

<a id="topic-6"></a>

## Constructions for 23

- [Charged A–B–A recognition](../../upper/construct23/AlternatingRecognition.md) · `upper/construct23/AlternatingRecognition.md`
- [Alternating priced checkerboard anchors](../../upper/construct23/AlternatingScores.md) · `upper/construct23/AlternatingScores.md`
- [Costed arrival unions](../../upper/construct23/arrival-union.md) · `upper/construct23/arrival-union.md`
- [B03 physical classification and priced supply](../../upper/construct23/B03Classification.md) · `upper/construct23/B03Classification.md`
- [B03 native frame linkage](../../upper/construct23/B03Predecessors.md) · `upper/construct23/B03Predecessors.md`
- [B03 punctured-slice certificate](../../upper/construct23/B03Puncture.md) · `upper/construct23/B03Puncture.md`
- [B09 priced product](../../upper/construct23/B09Product.md) · `upper/construct23/B09Product.md`
- [Shortened B09 heads](../../upper/construct23/B09ShortHeads.md) · `upper/construct23/B09ShortHeads.md`
- [B09 variable priced tails](../../upper/construct23/B09VariableTail.md) · `upper/construct23/B09VariableTail.md`
- [Batch receipt reconciliation](../../upper/construct23/batch-receipts.md) · `upper/construct23/batch-receipts.md`
- [Fixed-body row 307](../../upper/construct23/body307-11424/README.md) · `upper/construct23/body307-11424/README.md`
- [Row 307 bank delta](../../upper/construct23/body307-delta/README.md) · `upper/construct23/body307-delta/README.md`
- [Variable-anchor B-orbit certificates](../../upper/construct23/BOrbitForest.md) · `upper/construct23/BOrbitForest.md`
- [Legal named center fibers](../../upper/construct23/center-fiber-general.md) · `upper/construct23/center-fiber-general.md`
- [Physical center-fixed fiber](../../upper/construct23/center-fixed-fiber.md) · `upper/construct23/center-fixed-fiber.md`
- [Fixed-middle physical normalization](../../upper/construct23/ChargedTripleSlide.md) · `upper/construct23/ChargedTripleSlide.md`
- [Physical checkerboard patterns](../../upper/construct23/checker-pattern.md) · `upper/construct23/checker-pattern.md`
- [Transfer checkerboard certificates to the opposite side](../../upper/construct23/checker-side-swap.md) · `upper/construct23/checker-side-swap.md`
- [Earlier four-body closure snapshot](../../upper/construct23/closure180-audit/README.md) · `upper/construct23/closure180-audit/README.md`
- [Static review of common20](../../upper/construct23/common20-static-review.md) · `upper/construct23/common20-static-review.md`
- [Corner collision exclusion](../../upper/construct23/conjugate-collision.md) · `upper/construct23/conjugate-collision.md`
- [Corner loops and the limit of serial body solving](../../upper/construct23/corner-loops/README.md) · `upper/construct23/corner-loops/README.md`
- [Reusable corner-rank transport](../../upper/construct23/CornerTransport.md) · `upper/construct23/CornerTransport.md`
- [Depth-four mixed-route controls](../../upper/construct23/deep4-mixed.md) · `upper/construct23/deep4-mixed.md`
- [A–B–B–A priced family](../../upper/construct23/DoubleBScores.md) · `upper/construct23/DoubleBScores.md`
- [Priced eight-run physical generator](../../upper/construct23/EightRunPriced.md) · `upper/construct23/EightRunPriced.md`
- [Corrected face gate and depth-four union](../../upper/construct23/face-gate.md) · `upper/construct23/face-gate.md`
- [Constructive family snapshot 104 v1](../../upper/construct23/families/snapshots/104-v1/README.md) · `upper/construct23/families/snapshots/104-v1/README.md`
- [Family 215 physical linkage](../../upper/construct23/family215-linkage.md) · `upper/construct23/family215-linkage.md`
- [Slice 12 center-pair preflight](../../upper/construct23/Fiber12Preflight.md) · `upper/construct23/Fiber12Preflight.md`
- [Transport of the slice-12 center fiber](../../upper/construct23/Fiber12Transport.md) · `upper/construct23/Fiber12Transport.md`
- [Five-probe physical linkage](../../upper/construct23/FingerprintVerified.md) · `upper/construct23/FingerprintVerified.md`
- [Fixed two-run templates](../../upper/construct23/FiniteTwoRunSupply.md) · `upper/construct23/FiniteTwoRunSupply.md`
- [Fixed-body, multi-exit certificates](../../upper/construct23/FixedBodyPortfolio.md) · `upper/construct23/FixedBodyPortfolio.md`
- [Forward arrivals in an aligned frame](../../upper/construct23/forward-frame.md) · `upper/construct23/forward-frame.md`
- [Recognition of the indexed physical B orbit](../../upper/construct23/FullBRecognition.md) · `upper/construct23/FullBRecognition.md`
- [Kernel-checked transported corner family](../../upper/construct23/FullSymmetricCorner.md) · `upper/construct23/FullSymmetricCorner.md`
- [Physical gateway transport](../../upper/construct23/gateway-transport.md) · `upper/construct23/gateway-transport.md`
- [Two-turn guard lift](../../upper/construct23/guard219-lift.md) · `upper/construct23/guard219-lift.md`
- [Variable-cost guard lift](../../upper/construct23/guard220-layers.md) · `upper/construct23/guard220-layers.md`
- [Universal selective guard linkage](../../upper/construct23/guard221-universal.md) · `upper/construct23/guard221-universal.md`
- [Physical capacity and slice-fiber reductions](../../upper/construct23/guard221/capacity-and-fibers.md) · `upper/construct23/guard221/capacity-and-fibers.md`
- [Costed physical fit](../../upper/construct23/guard221/costed-transport.md) · `upper/construct23/guard221/costed-transport.md`
- [A final move after the shared tail](../../upper/construct23/guard221/final-move.md) · `upper/construct23/guard221/final-move.md`
- [Shared corner bank across selected slices](../../upper/construct23/guard221/multi-slice.md) · `upper/construct23/guard221/multi-slice.md`
- [Selected-slice corner certificates](../../upper/construct23/guard221/selected-corner-family.md) · `upper/construct23/guard221/selected-corner-family.md`
- [Mixed-center slice words](../../upper/construct23/guard221/slice-words.md) · `upper/construct23/guard221/slice-words.md`
- [Symmetry-selective guard transport](../../upper/construct23/guard221/symmetry-transfer.md) · `upper/construct23/guard221/symmetry-transfer.md`
- [Interleaved anchor linkage](../../upper/construct23/GuardInterleaved.md) · `upper/construct23/GuardInterleaved.md`
- [Independent priced runs](../../upper/construct23/IndependentPricedRuns.md) · `upper/construct23/IndependentPricedRuns.md`
- [Row 307 indexed gap receipts](../../upper/construct23/index307-audit/README.md) · `upper/construct23/index307-audit/README.md`
- [Indexed union at join205](../../upper/construct23/indexed-union205/README.md) · `upper/construct23/indexed-union205/README.md`
- [Padding interrupted checkerboard paths](../../upper/construct23/interrupted-paths.md) · `upper/construct23/interrupted-paths.md`
- [Rebuilt draw-55 receipts and aligned costed unions](../../upper/construct23/join186.md) · `upper/construct23/join186.md`
- [Join 205 reconciliation](../../upper/construct23/join205-verified/README.md) · `upper/construct23/join205-verified/README.md`
- [Lift102 witness audit](../../upper/construct23/lift102-audit/README.md) · `upper/construct23/lift102-audit/README.md`
- [Lift118 witness audit](../../upper/construct23/lift118-audit/README.md) · `upper/construct23/lift118-audit/README.md`
- [Lift125](../../upper/construct23/lift125-audit/README.md) · `upper/construct23/lift125-audit/README.md`
- [Pi five-interruption witness reconciliation](../../upper/construct23/lift78-audit/README.md) · `upper/construct23/lift78-audit/README.md`
- [Charged long-head product](../../upper/construct23/LongHead21Product.md) · `upper/construct23/LongHead21Product.md`
- [Long-head / short-tail run plans](../../upper/construct23/LongHeadRunPlans.md) · `upper/construct23/LongHeadRunPlans.md`
- [Long head, short tail](../../upper/construct23/LongHeadShortTail.md) · `upper/construct23/LongHeadShortTail.md`
- [Two-turn middle obstruction](../../upper/construct23/MiddleTwoObstruction.md) · `upper/construct23/MiddleTwoObstruction.md`
- [Complete price-minimal short-triple catalogue](../../upper/construct23/MinimalTripleCatalogue.md) · `upper/construct23/MinimalTripleCatalogue.md`
- [Costed mixed bodies and corner corrections](../../upper/construct23/mixed-corner-proof.md) · `upper/construct23/mixed-corner-proof.md`
- [Charged access to the translated catalogue](../../upper/construct23/MixedAccessCapacity.md) · `upper/construct23/MixedAccessCapacity.md`
- [Priced translated-family portfolio](../../upper/construct23/MixedPricedPortfolio.md) · `upper/construct23/MixedPricedPortfolio.md`
- [Joint tip and ring signatures](../../upper/construct23/MixedSignatureForest.md) · `upper/construct23/MixedSignatureForest.md`
- [Recognition of translated slice certificates](../../upper/construct23/MixedSliceRecognition.md) · `upper/construct23/MixedSliceRecognition.md`
- [Mixed continuations of the literal slice](../../upper/construct23/MixedSliceTranslations.md) · `upper/construct23/MixedSliceTranslations.md`
- [Boundary fusions](../../upper/construct23/multibody-results/boundary-arrivals.md) · `upper/construct23/multibody-results/boundary-arrivals.md`
- [Edge entrance screen](../../upper/construct23/multibody-results/entrance-screen.md) · `upper/construct23/multibody-results/entrance-screen.md`
- [Nested multi-body certificates](../../upper/construct23/multibody-results/README.md) · `upper/construct23/multibody-results/README.md`
- [Reordered middle and correction banks](../../upper/construct23/multibody-results/reordered.md) · `upper/construct23/multibody-results/reordered.md`
- [Reusable priced multi-arrival cover](../../upper/construct23/multihead/multi-arrival.md) · `upper/construct23/multihead/multi-arrival.md`
- [One checked partition-cover rule](../../upper/construct23/multihead/partition-rule.md) · `upper/construct23/multihead/partition-rule.md`
- [One physical 13-turn multihead control](../../upper/construct23/multihead/pilot13.md) · `upper/construct23/multihead/pilot13.md`
- [Multihead B-orbit certificates](../../upper/construct23/multihead/README.md) · `upper/construct23/multihead/README.md`
- [Shared conditional certificate for 72 followed by B](../../upper/construct23/multihead/symbolic72.md) · `upper/construct23/multihead/symbolic72.md`
- [Charged multi-run recognition](../../upper/construct23/MultiRunRecognition.md) · `upper/construct23/MultiRunRecognition.md`
- [Charged multi-segment families](../../upper/construct23/MultiSegmentFamily.md) · `upper/construct23/MultiSegmentFamily.md`
- [Variable B trits and short exits](../../upper/construct23/MultiTritSuffix.md) · `upper/construct23/MultiTritSuffix.md`
- [Transported all-trit families](../../upper/construct23/MultiTritTransport.md) · `upper/construct23/MultiTritTransport.md`
- [Named-slice charged portfolio](../../upper/construct23/NamedSlicePortfolio.md) · `upper/construct23/NamedSlicePortfolio.md`
- [Native alignment sample](../../upper/construct23/native-graph-sample.md) · `upper/construct23/native-graph-sample.md`
- [Fixed-trit physical certificate in the native move model](../../upper/construct23/NativeSliceLink.md) · `upper/construct23/NativeSliceLink.md`
- [Eleven B blocks](../../upper/construct23/neighbor-stage/eleven-blocks.md) · `upper/construct23/neighbor-stage/eleven-blocks.md`
- [Eight-neighbour stage certificate](../../upper/construct23/neighbor-stage/README.md) · `upper/construct23/neighbor-stage/README.md`
- [Propagating a witnessed edge maximum](../../upper/construct23/orbit-maximum.md) · `upper/construct23/orbit-maximum.md`
- [Overlapping arrivals in one B orbit](../../upper/construct23/OrbitUnion.md) · `upper/construct23/OrbitUnion.md`
- [Packed physical replay pilot](../../upper/construct23/packed-pilot/README.md) · `upper/construct23/packed-pilot/README.md`
- [Paired-corner receipts](../../upper/construct23/paired-corner/README.md) · `upper/construct23/paired-corner/README.md`
- [Parameterized physical certificates](../../upper/construct23/parametric-family.md) · `upper/construct23/parametric-family.md`
- [Physical portfolios with charged exits](../../upper/construct23/PhysicalPortfolio.md) · `upper/construct23/PhysicalPortfolio.md`
- [Complete raw fallback for charged short triples](../../upper/construct23/PhysicalRunDecomposition.md) · `upper/construct23/PhysicalRunDecomposition.md`
- [Pi177 repair certificates](../../upper/construct23/pi177/README.md) · `upper/construct23/pi177/README.md`
- [Pi182 split-product interface](../../upper/construct23/pi182-control/README.md) · `upper/construct23/pi182-control/README.md`
- [Pi audit of the costed frozen B route](../../upper/construct23/PiFullBCount.md) · `upper/construct23/PiFullBCount.md`
- [Priced short-run supply](../../upper/construct23/PricedScheduleSupply.md) · `upper/construct23/PricedScheduleSupply.md`
- [Charged mixed seams](../../upper/construct23/PricedSeamForest.md) · `upper/construct23/PricedSeamForest.md`
- [Exact priced named-slice gate](../../upper/construct23/PricedSliceGate.md) · `upper/construct23/PricedSliceGate.md`
- [Charged short-triple recognition](../../upper/construct23/PricedTripleRoute.md) · `upper/construct23/PricedTripleRoute.md`
- [Projected head and full B orbit](../../upper/construct23/ProjectedHead.md) · `upper/construct23/ProjectedHead.md`
- [Priced multi-orbit certificate](../../upper/construct23/ProjectedPalette.md) · `upper/construct23/ProjectedPalette.md`
- [Target-owned priced B segments](../../upper/construct23/ProjectedTarget.md) · `upper/construct23/ProjectedTarget.md`
- [Projection screens and controls](../../upper/construct23/projection-screen.md) · `upper/construct23/projection-screen.md`
- [Uniform center projections and prefix certificates](../../upper/construct23/projection-uniform.md) · `upper/construct23/projection-uniform.md`
- [Shortening existing 23-turn ledgers](../../upper/construct23/README.md) · `upper/construct23/README.md`
- [Target-owned constructive screen](../../upper/construct23/residual23/README.md) · `upper/construct23/residual23/README.md`
- [Single B-segment substitution and dense masks](../../upper/construct23/segment-bitmap-review.md) · `upper/construct23/segment-bitmap-review.md`
- [Selected-slice eight-run supply](../../upper/construct23/SelectedEightCore.md) · `upper/construct23/SelectedEightCore.md`
- [Selected-trit physical linkage](../../upper/construct23/SelectedTritLink.md) · `upper/construct23/SelectedTritLink.md`
- [Selected trit in named-slice coordinates](../../upper/construct23/SelectedTritPortfolio.md) · `upper/construct23/SelectedTritPortfolio.md`
- [Three deficient edge classes](../../upper/construct23/seven_run/README.md) · `upper/construct23/seven_run/README.md`
- [Frozen shared180 replay at 92,020](../../upper/construct23/shared92020-audit/README.md) · `upper/construct23/shared92020-audit/README.md`
- [Frozen 92,115 checkpoint delta](../../upper/construct23/shared92115-delta/README.md) · `upper/construct23/shared92115-delta/README.md`
- [Frozen 92,139 checkpoint](../../upper/construct23/shared92139-delta/README.md) · `upper/construct23/shared92139-delta/README.md`
- [Frozen 92,151 checkpoint](../../upper/construct23/shared92151-delta/README.md) · `upper/construct23/shared92151-delta/README.md`
- [Four-primary-body physical panel at 92,158](../../upper/construct23/shared92158-panel/README.md) · `upper/construct23/shared92158-panel/README.md`
- [Eight-body physical panel at 92,160](../../upper/construct23/shared92160-panel/README.md) · `upper/construct23/shared92160-panel/README.md`
- [Short source bank](../../upper/construct23/shortbank/README.md) · `upper/construct23/shortbank/README.md`
- [Physical separation for one priced endpoint](../../upper/construct23/SingleBodyProbe.md) · `upper/construct23/SingleBodyProbe.md`
- [Paired images of the fixed slice-6 fiber](../../upper/construct23/SliceSignature.md) · `upper/construct23/SliceSignature.md`
- [Exact selected-slice intersection](../../upper/construct23/SliceTrits.md) · `upper/construct23/SliceTrits.md`
- [Ordered-product test on frozen residual targets](../../upper/construct23/symbolic-targets/README.md) · `upper/construct23/symbolic-targets/README.md`
- [Synchronized checkerboard fibres](../../upper/construct23/synchronized-fibres.md) · `upper/construct23/synchronized-fibres.md`
- [Tail-mask coordinate audit](../../upper/construct23/tail-mask-audit.md) · `upper/construct23/tail-mask-audit.md`
- [Bounded trajectory and window tests](../../upper/construct23/trajectory-results/README.md) · `upper/construct23/trajectory-results/README.md`
- [Parameterized transfer and sparse translated balls](../../upper/construct23/transfer-and-balls.md) · `upper/construct23/transfer-and-balls.md`
- [Boundary transfer experiments](../../upper/construct23/TRANSFER.md) · `upper/construct23/TRANSFER.md`
- [Finite transporter search](../../upper/construct23/transport-search.md) · `upper/construct23/transport-search.md`
- [Ownership at an anchor trit](../../upper/construct23/trit-anchor-owner.md) · `upper/construct23/trit-anchor-owner.md`
- [Ownership across opposite-board trits](../../upper/construct23/trit-ownership.md) · `upper/construct23/trit-ownership.md`
- [Uniform corner-bank anchor obstruction](../../upper/construct23/UniformAnchorCapacity.md) · `upper/construct23/UniformAnchorCapacity.md`
- [Corner correction banks](../../upper/construct23/universal-corners/README.md) · `upper/construct23/universal-corners/README.md`
- [Priced checkerboard certificates](../../upper/construct23/VariableChecker.md) · `upper/construct23/VariableChecker.md`
- [Variable priced short runs](../../upper/construct23/VariableShortRuns.md) · `upper/construct23/VariableShortRuns.md`
- [Selected slice 6, fixed entrance and trit](../../upper/construct23/WeakSliceCore.md) · `upper/construct23/WeakSliceCore.md`
- [Integer multiplicity bound](../../upper/construct23/weighted-multiplicity.md) · `upper/construct23/weighted-multiplicity.md`
- [Whole named-slice criterion](../../upper/construct23/WholeSliceCornerBank.md) · `upper/construct23/WholeSliceCornerBank.md`

<a id="topic-7"></a>

## Corner coverage pilots

- [Constructive waves 52–56](../../upper/construct23/body_pilot/constructive-waves.md) · `upper/construct23/body_pilot/constructive-waves.md`
- [Boundary rewrite pilot](../../upper/construct23/body_pilot/interleaved-boundary-pilot.md) · `upper/construct23/body_pilot/interleaved-boundary-pilot.md`
- [Near-family batch 53](../../upper/construct23/body_pilot/near-batch53/README.md) · `upper/construct23/body_pilot/near-batch53/README.md`
- [Full-family certificates for waves 192 and 193](../../upper/construct23/body_pilot/near-wave193/BUNDLE.md) · `upper/construct23/body_pilot/near-wave193/BUNDLE.md`
- [Full-family certificates for wave 194](../../upper/construct23/body_pilot/near-wave194/BUNDLE.md) · `upper/construct23/body_pilot/near-wave194/BUNDLE.md`
- [Full-family certificates for wave 195](../../upper/construct23/body_pilot/near-wave195/BUNDLE.md) · `upper/construct23/body_pilot/near-wave195/BUNDLE.md`
- [Full-family certificates from wave 197](../../upper/construct23/body_pilot/near-wave199/BUNDLE.md) · `upper/construct23/body_pilot/near-wave199/BUNDLE.md`
- [Imported free-body certificate](../../upper/construct23/body_pilot/neighbor-wave196/README.md) · `upper/construct23/body_pilot/neighbor-wave196/README.md`
- [Pooled two-turn certificates](../../upper/construct23/body_pilot/neighbor-wave198/README.md) · `upper/construct23/body_pilot/neighbor-wave198/README.md`
- [Pooled two-turn transfer to three new bodies](../../upper/construct23/body_pilot/neighbor-wave200/README.md) · `upper/construct23/body_pilot/neighbor-wave200/README.md`
- [Eight full bodies from pooled two-turn offers](../../upper/construct23/body_pilot/neighbor-wave201/README.md) · `upper/construct23/body_pilot/neighbor-wave201/README.md`
- [Six pooled bodies with bounded residual repairs](../../upper/construct23/body_pilot/neighbor-wave202/README.md) · `upper/construct23/body_pilot/neighbor-wave202/README.md`
- [Three pooled bodies and a three-turn pilot](../../upper/construct23/body_pilot/neighbor-wave203/README.md) · `upper/construct23/body_pilot/neighbor-wave203/README.md`
- [Nine pooled bodies with bounded residual repairs](../../upper/construct23/body_pilot/neighbor-wave204/README.md) · `upper/construct23/body_pilot/neighbor-wave204/README.md`
- [Pooled family batch 205](../../upper/construct23/body_pilot/neighbor-wave205/README.md) · `upper/construct23/body_pilot/neighbor-wave205/README.md`
- [Pooled family batch 206](../../upper/construct23/body_pilot/neighbor-wave206/README.md) · `upper/construct23/body_pilot/neighbor-wave206/README.md`
- [Pooled family batch 207](../../upper/construct23/body_pilot/neighbor-wave207/README.md) · `upper/construct23/body_pilot/neighbor-wave207/README.md`
- [Pooled family batch 208](../../upper/construct23/body_pilot/neighbor-wave208/README.md) · `upper/construct23/body_pilot/neighbor-wave208/README.md`
- [Pooled family batch 209](../../upper/construct23/body_pilot/neighbor-wave209/README.md) · `upper/construct23/body_pilot/neighbor-wave209/README.md`
- [Pooled constructive families, snapshot 70](../../upper/construct23/body_pilot/pooled-constructive-70.md) · `upper/construct23/body_pilot/pooled-constructive-70.md`
- [Fixed-body 23-turn pilot](../../upper/construct23/body_pilot/README.md) · `upper/construct23/body_pilot/README.md`
- [Indexed family 658 closure](../../upper/construct23/body_pilot/row658/README.md) · `upper/construct23/body_pilot/row658/README.md`

<a id="topic-8"></a>

## Global search · centres and slices

- [A complete-block baseline on every B edge stripe](../../lower/h200/global-checker-all-stripes.md) · `lower/h200/global-checker-all-stripes.md`
- [Fixed-trit core fiber test](../../lower/h200/global-checker-fixed-trit-fiber.md) · `lower/h200/global-checker-fixed-trit-fiber.md`
- [Selected-side full-state audit](../../lower/h200/global-checker-guard-slice-audit.md) · `lower/h200/global-checker-guard-slice-audit.md`
- [Two paid interruptions and a full-state witness](../../lower/h200/global-checker-interleaved-fiber.md) · `lower/h200/global-checker-interleaved-fiber.md`
- [Costed multi-run stripes](../../lower/h200/global-checker-multirun-stripe.md) · `lower/h200/global-checker-multirun-stripe.md`
- [Fixed-edge palette atlas](../../lower/h200/global-checker-palette-atlas-slices.md) · `lower/h200/global-checker-palette-atlas-slices.md`
- [Priced pre-triple center gate](../../lower/h200/global-checker-short-triple-palette.md) · `lower/h200/global-checker-short-triple-palette.md`
- [Priced sparse stripe residuals](../../lower/h200/global-checker-stripe-price-masks.md) · `lower/h200/global-checker-stripe-price-masks.md`
- [Sparse exact residuals on pinned stripes](../../lower/h200/global-checker-stripe-residual-gate.md) · `lower/h200/global-checker-stripe-residual-gate.md`
- [Side-preserving symmetry reduction of checkerboard blocks](../../lower/h200/global-checker-stripe-symmetry.md) · `lower/h200/global-checker-stripe-symmetry.md`
- [Priced three-run stripe gate](../../lower/h200/global-checker-three-run-stripe.md) · `lower/h200/global-checker-three-run-stripe.md`
- [Joint unlabelled-centre distance](../../lower/h200/global_checker_center_pair.md) · `lower/h200/global_checker_center_pair.md`
- [Obstruction to a uniform centre-first split](../../lower/h200/global_checker_center_return.md) · `lower/h200/global_checker_center_return.md`
- [Frozen repeated-edge stripe audit](../../lower/h200/global_checker_frozen_stripe.md) · `lower/h200/global_checker_frozen_stripe.md`
- [Shared-edge and stripe audit](../../lower/h200/global_checker_stripe_audit.md) · `lower/h200/global_checker_stripe_audit.md`
- [Body-major target scheduling](../../lower/h200/global_checker_stripe_schedule.md) · `lower/h200/global_checker_stripe_schedule.md`
- [Searching 576 centre assignments together](../../lower/h200/GLOBAL_PALETTE.md) · `lower/h200/GLOBAL_PALETTE.md`

<a id="topic-9"></a>

## Global search · counting restrictions

- [Charged target-selected sources and the short-triple grammar](../../lower/h200/global-checker-all-goal-priced-prefix-capacity.md) · `lower/h200/global-checker-all-goal-priced-prefix-capacity.md`
- [Capacity of a single checkerboard continuation](../../lower/h200/global-checker-coset-ceiling.md) · `lower/h200/global-checker-coset-ceiling.md`
- [Capacity of a charged prefix, short triple and B tail](../../lower/h200/global-checker-priced-prefix-capacity.md) · `lower/h200/global-checker-priced-prefix-capacity.md`
- [Global bound by checkerboard run count](../../lower/h200/global-checker-run-capacity.md) · `lower/h200/global-checker-run-capacity.md`
- [How many alternating checkerboard runs are necessary?](../../lower/h200/global-checker-run-ceiling.md) · `lower/h200/global-checker-run-ceiling.md`
- [Priced trit schedules on a fixed body](../../lower/h200/global-checker-schedule-capacity.md) · `lower/h200/global-checker-schedule-capacity.md`
- [Limits of state-level inversion](../../lower/h200/global_checker_inverse_capacity.md) · `lower/h200/global_checker_inverse_capacity.md`
- [Capacity of slack propagation](../../lower/h200/global_checker_slack_capacity.md) · `lower/h200/global_checker_slack_capacity.md`
- [Three-projection binary cost ceiling](../../lower/h200/global_checker_three_cost_ceiling.md) · `lower/h200/global_checker_three_cost_ceiling.md`

<a id="topic-10"></a>

## Global search · joins, routes and transfers

- [Target-first four-run membership](../../lower/h200/global-checker-adaptive-four-run.md) · `lower/h200/global-checker-adaptive-four-run.md`
- [All physical nine-turn corner corrections](../../lower/h200/global-checker-all-nine-corrections.md) · `lower/h200/global-checker-all-nine-corrections.md`
- [All pinned sources with a single prefix turn](../../lower/h200/global-checker-all-prefix-triple-gate.md) · `lower/h200/global-checker-all-prefix-triple-gate.md`
- [Union obstruction for short alternating runs](../../lower/h200/global-checker-all-short.md) · `lower/h200/global-checker-all-short.md`
- [Two ways into the same finishing block](../../lower/h200/global-checker-arrivals.md) · `lower/h200/global-checker-arrivals.md`
- [Six-turn transfer from the fixed-edge palette atlas](../../lower/h200/global-checker-atlas-priced-transfer.md) · `lower/h200/global-checker-atlas-priced-transfer.md`
- [Joint board-price and head-price gate](../../lower/h200/global-checker-board-price-projection.md) · `lower/h200/global-checker-board-price-projection.md`
- [B04 target-conditioned alignment gate through twelve](../../lower/h200/global-checker-body-corner-12.md) · `lower/h200/global-checker-body-corner-12.md`
- [B04: the first priced corner-correction boundary](../../lower/h200/global-checker-body-corner-13.md) · `lower/h200/global-checker-body-corner-13.md`
- [Target-conditioned body-to-corner gate](../../lower/h200/global-checker-body-corner-gate.md) · `lower/h200/global-checker-body-corner-gate.md`
- [Counting distinct positions with two checkerboard ends](../../lower/h200/global-checker-cells.md) · `lower/h200/global-checker-cells.md`
- [Interleaved heads with a cheap final run](../../lower/h200/global-checker-cheap-tail.md) · `lower/h200/global-checker-cheap-tail.md`
- [Shared priced trit join on slice 12](../../lower/h200/global-checker-cheap-trit-join.md) · `lower/h200/global-checker-cheap-trit-join.md`
- [Complementary entry and common-prefix transfer](../../lower/h200/global-checker-complementary-report.md) · `lower/h200/global-checker-complementary-report.md`
- [A Lean criterion for two aligned checkerboard entries](../../lower/h200/global-checker-corner-criterion.md) · `lower/h200/global-checker-corner-criterion.md`
- [How much does a choice of finishing faces buy?](../../lower/h200/global-checker-cross.md) · `lower/h200/global-checker-cross.md`
- [How many turns must come from each face class?](../../lower/h200/global-checker-demand.md) · `lower/h200/global-checker-demand.md`
- [A symmetry test using both centre rows](../../lower/h200/global-checker-double.md) · `lower/h200/global-checker-double.md`
- [Priced entry transfer and exact short-entry blocks](../../lower/h200/global-checker-entry-transfer.md) · `lower/h200/global-checker-entry-transfer.md`
- [Edge-normalized search](../../lower/h200/global-checker-face-cosets.md) · `lower/h200/global-checker-face-cosets.md`
- [Target-conditioned face-sequence gate](../../lower/h200/global-checker-face-skeleton.md) · `lower/h200/global-checker-face-skeleton.md`
- [Index-12 face subgroups and the 23-turn budget](../../lower/h200/global-checker-face-transversal.md) · `lower/h200/global-checker-face-transversal.md`
- [Four-block decision diagram diagnostic](../../lower/h200/global-checker-factor-mdd.md) · `lower/h200/global-checker-factor-mdd.md`
- [Five-run target-first join and six-run control](../../lower/h200/global-checker-five-six-run.md) · `lower/h200/global-checker-five-six-run.md`
- [Charged mixed-run schedule supply](../../lower/h200/global-checker-fixed-schedule-supply.md) · `lower/h200/global-checker-fixed-schedule-supply.md`
- [Capacity of fixed 13 + checkerboard certificates](../../lower/h200/global-checker-fixed13.md) · `lower/h200/global-checker-fixed13.md`
- [Compressed four-run fiber](../../lower/h200/global-checker-four-run-report.md) · `lower/h200/global-checker-four-run-report.md`
- [Four checkerboard runs on shared180](../../lower/h200/global-checker-four180.md) · `lower/h200/global-checker-four180.md`
- [Costed capacity of longer gateway templates](../../lower/h200/global-checker-gateway-long.md) · `lower/h200/global-checker-gateway-long.md`
- [A high-impact guard-lifting hypothesis](../../lower/h200/global-checker-guard-lift.md) · `lower/h200/global-checker-guard-lift.md`
- [Charged alternating checkerboard routes: selected-slice veto](../../lower/h200/global-checker-interleaved-projection.md) · `lower/h200/global-checker-interleaved-projection.md`
- [Fixed center-pair bound with charged interleavings](../../lower/h200/global-checker-interleaved-stabilizer.md) · `lower/h200/global-checker-interleaved-stabilizer.md`
- [Trimming setup tails in the one-interruption bound](../../lower/h200/global-checker-interrupt-trim.md) · `lower/h200/global-checker-interrupt-trim.md`
- [One interruption after a 12-turn setup](../../lower/h200/global-checker-interrupt.md) · `lower/h200/global-checker-interrupt.md`
- [Joint priced projection](../../lower/h200/global-checker-joint-named-projection.md) · `lower/h200/global-checker-joint-named-projection.md`
- [Edge alignments and the limit of retaining one route](../../lower/h200/global-checker-limits.md) · `lower/h200/global-checker-limits.md`
- [Pricing twelve related keys together](../../lower/h200/global-checker-line-bundle.md) · `lower/h200/global-checker-line-bundle.md`
- [Whole-palette search capacity](../../lower/h200/global-checker-line-cover.md) · `lower/h200/global-checker-line-cover.md`
- [Shared checkerboard transfers on one symbolic region](../../lower/h200/global-checker-line-orbit.md) · `lower/h200/global-checker-line-orbit.md`
- [Removing unaffordable entries from the overlap allowance](../../lower/h200/global-checker-line-trim.md) · `lower/h200/global-checker-line-trim.md`
- [Priced short tails on long heads](../../lower/h200/global-checker-long-head-priced4.md) · `lower/h200/global-checker-long-head-priced4.md`
- [Long heads with short tails on the named slices](../../lower/h200/global-checker-long-head-projection.md) · `lower/h200/global-checker-long-head-projection.md`
- [Charged middle families and their limits](../../lower/h200/global-checker-long-middle.md) · `lower/h200/global-checker-long-middle.md`
- [Sharing a 10 + 13 search across FTO families](../../lower/h200/global-checker-meet.md) · `lower/h200/global-checker-meet.md`
- [Two entries with different edge rotations](../../lower/h200/global-checker-mixed-offsets.md) · `lower/h200/global-checker-mixed-offsets.md`
- [Limit of site-relabelled certificate transfer](../../lower/h200/global-checker-move-normalizer.md) · `lower/h200/global-checker-move-normalizer.md`
- [Named-color long-head projection](../../lower/h200/global-checker-named-head-projection.md) · `lower/h200/global-checker-named-head-projection.md`
- [Individual named-slice bounds for charged interleavings](../../lower/h200/global-checker-named-projection.md) · `lower/h200/global-checker-named-projection.md`
- [Native price-two trit join on five slice-12 bodies](../../lower/h200/global-checker-native-trit-join.md) · `lower/h200/global-checker-native-trit-join.md`
- [Permuted price profiles from the positive controls](../../lower/h200/global-checker-observed-price-profiles.md) · `lower/h200/global-checker-observed-price-profiles.md`
- [Alternating routes with a limited number of long runs](../../lower/h200/global-checker-one-long.md) · `lower/h200/global-checker-one-long.md`
- [Packed checkerboard certificates](../../lower/h200/global-checker-packed.md) · `lower/h200/global-checker-packed.md`
- [Priced two-run coverage and a frontier obstruction](../../lower/h200/global-checker-paid-pair.md) · `lower/h200/global-checker-paid-pair.md`
- [A-side paired certificates](../../lower/h200/global-checker-paired-lean.md) · `lower/h200/global-checker-paired-lean.md`
- [A complete index for symmetric FTO positions](../../lower/h200/global-checker-panels.md) · `lower/h200/global-checker-panels.md`
- [Shared-opening piece certificates](../../lower/h200/global-checker-parallel-piece-certificate.md) · `lower/h200/global-checker-parallel-piece-certificate.md`
- [Exact bounded priced union with a changed pre-triple state](../../lower/h200/global-checker-prefix-triple-union.md) · `lower/h200/global-checker-prefix-triple-union.md`
- [Edge-join cost of the observed 21-turn profiles](../../lower/h200/global-checker-price-join-cost.md) · `lower/h200/global-checker-price-join-cost.md`
- [Positive witness check of the priced gate](../../lower/h200/global-checker-price-witness-audit.md) · `lower/h200/global-checker-price-witness-audit.md`
- [Priced atlas transfer: whole-slice gate](../../lower/h200/global-checker-priced-atlas-gate.md) · `lower/h200/global-checker-priced-atlas-gate.md`
- [Priced two-core sheets and mixed-seam unions](../../lower/h200/global-checker-priced-sheets.md) · `lower/h200/global-checker-priced-sheets.md`
- [Eight-run price-profile edge join](../../lower/h200/global-checker-profile-edge-join.md) · `lower/h200/global-checker-profile-edge-join.md`
- [Disjoint two-checkerboard coverage within 23 moves](../../lower/h200/global-checker-rectangle.md) · `lower/h200/global-checker-rectangle.md`
- [Repeated-edge full symmetry union](../../lower/h200/global-checker-repeat-sym-union.md) · `lower/h200/global-checker-repeat-sym-union.md`
- [Local checks on mixed entries and candidate exclusion](../../lower/h200/global-checker-research-checks.md) · `lower/h200/global-checker-research-checks.md`
- [Charged obstruction for many short alternating runs](../../lower/h200/global-checker-run-excess.md) · `lower/h200/global-checker-run-excess.md`
- [Sliding-frontier bound on alternating runs](../../lower/h200/global-checker-run-frontier.md) · `lower/h200/global-checker-run-frontier.md`
- [Union of charged routes and unrestricted short run counts](../../lower/h200/global-checker-run-union.md) · `lower/h200/global-checker-run-union.md`
- [Testing a whole centre row with three examples](../../lower/h200/global-checker-same.md) · `lower/h200/global-checker-same.md`
- [Finite target scheduling](../../lower/h200/global-checker-schedule-lean.md) · `lower/h200/global-checker-schedule-lean.md`
- [Costed multi-segment supply on the selected slices](../../lower/h200/global-checker-segment-supply.md) · `lower/h200/global-checker-segment-supply.md`
- [Seven-body schedule integration](../../lower/h200/global-checker-seven.md) · `lower/h200/global-checker-seven.md`
- [Shared six-run opposite-palette atlas](../../lower/h200/global-checker-shared-six.md) · `lower/h200/global-checker-shared-six.md`
- [Priced many-run projection after the B03 patch](../../lower/h200/global-checker-short-head-projection.md) · `lower/h200/global-checker-short-head-projection.md`
- [Capped short-run obstruction](../../lower/h200/global-checker-short-slide.md) · `lower/h200/global-checker-short-slide.md`
- [Short-triple extension of the 15-source inventory](../../lower/h200/global-checker-short-triple-inventory.md) · `lower/h200/global-checker-short-triple-inventory.md`
- [Diagonal quotient of the six-run atlas](../../lower/h200/global-checker-six-diagonal.md) · `lower/h200/global-checker-six-diagonal.md`
- [Matched-edge frame and trit transfer](../../lower/h200/global-checker-six-frames.md) · `lower/h200/global-checker-six-frames.md`
- [Six-run transfer over a free palette orbit](../../lower/h200/global-checker-six-orbit-transfer.md) · `lower/h200/global-checker-six-orbit-transfer.md`
- [Charged transfer of the diagonal atlas](../../lower/h200/global-checker-six-transfer.md) · `lower/h200/global-checker-six-transfer.md`
- [Three checkerboard runs](../../lower/h200/global-checker-three-run.md) · `lower/h200/global-checker-three-run.md`
- [Shared edge-product bucket preflight](../../lower/h200/global-checker-trit-bucket-preflight.md) · `lower/h200/global-checker-trit-bucket-preflight.md`
- [Side-changing mixed priced trit exchanges](../../lower/h200/global-checker-trit-exchange.md) · `lower/h200/global-checker-trit-exchange.md`
- [Necessary opening length for two checkerboard runs](../../lower/h200/global-checker-two-run-cap.md) · `lower/h200/global-checker-two-run-cap.md`
- [Charged two-run tails on fixed-edge stripes](../../lower/h200/global-checker-two-run-tail.md) · `lower/h200/global-checker-two-run-tail.md`
- [Two-turn whole-body transfer screen](../../lower/h200/global-checker-two-turn.md) · `lower/h200/global-checker-two-turn.md`
- [Three-run membership and short-anchor capacity](../../lower/h200/global-checker-unseamed-report.md) · `lower/h200/global-checker-unseamed-report.md`
- [Weighted checkerboard certificates](../../lower/h200/global-checker-weighted-lean.md) · `lower/h200/global-checker-weighted-lean.md`
- [Joint coverage by weighted entries](../../lower/h200/global-checker-weighted-list.md) · `lower/h200/global-checker-weighted-list.md`
- [Fifteen-turn extension pilot](../../lower/h200/global-checker-weighted15.md) · `lower/h200/global-checker-weighted15.md`
- [Sixteen-turn entry pilot](../../lower/h200/global-checker-weighted16.md) · `lower/h200/global-checker-weighted16.md`
- [Seventeen-turn entry pilot](../../lower/h200/global-checker-weighted17.md) · `lower/h200/global-checker-weighted17.md`
- [Counting the second setup on the face-turning octahedron](../../lower/h200/global-frontier-adaptive.md) · `lower/h200/global-frontier-adaptive.md`
- [Counting shared continuations in an 11+12 search](../../lower/h200/global-frontier-catalog.md) · `lower/h200/global-frontier-catalog.md`
- [Testing a proposed set of intermediate patterns](../../lower/h200/global-frontier-gates.md) · `lower/h200/global-frontier-gates.md`
- [A guaranteed set of 23-turn solutions in each short projection](../../lower/h200/global-frontier.md) · `lower/h200/global-frontier.md`
- [Which 23-turn constructions can cover the FTO?](../../lower/h200/global-products.md) · `lower/h200/global-products.md`
- [Pruning FTO suffixes across all families](../../lower/h200/global-template.md) · `lower/h200/global-template.md`
- [Absorbing the first setup turn](../../lower/h200/global_checker_absorb.md) · `lower/h200/global_checker_absorb.md`
- [Body-local bridges and slack certificates](../../lower/h200/global_checker_body_extensions.md) · `lower/h200/global_checker_body_extensions.md`
- [Body 6576 — indexed certificate and remaining obligations](../../lower/h200/global_checker_body_rank_link.md) · `lower/h200/global_checker_body_rank_link.md`
- [Compressed edge catalogue audit](../../lower/h200/global_checker_catalogue_audit.md) · `lower/h200/global_checker_catalogue_audit.md`
- [Centre checkpoint capacity](../../lower/h200/global_checker_checkpoint.md) · `lower/h200/global_checker_checkpoint.md`
- [Checkpoints near solved centre colours](../../lower/h200/global_checker_checkpoint_near.md) · `lower/h200/global_checker_checkpoint_near.md`
- [Conjugate intersections for checkerboard runs](../../lower/h200/global_checker_conjugate_probe.md) · `lower/h200/global_checker_conjugate_probe.md`
- [Two-palette binary cost partition](../../lower/h200/global_checker_cost_partition.md) · `lower/h200/global_checker_cost_partition.md`
- [Cost-partition pattern bound pilot](../../lower/h200/global_checker_cost_pdb.md) · `lower/h200/global_checker_cost_pdb.md`
- [Edge checkpoint delay](../../lower/h200/global_checker_edge_detour.md) · `lower/h200/global_checker_edge_detour.md`
- [Full-edge distance projection](../../lower/h200/global_checker_edge_distance.md) · `lower/h200/global_checker_edge_distance.md`
- [Limits on greedy edge descent](../../lower/h200/global_checker_edge_progress.md) · `lower/h200/global_checker_edge_progress.md`
- [Exact incidence cuts for partial checkerboard catalogues](../../lower/h200/global_checker_exact_cut.md) · `lower/h200/global_checker_exact_cut.md`
- [Direct addressing of free-edge targets](../../lower/h200/global_checker_free_index.md) · `lower/h200/global_checker_free_index.md`
- [Indexed near-family residuals](../../lower/h200/global_checker_index_residual.md) · `lower/h200/global_checker_index_residual.md`
- [Checkerboard products and overlap](../../lower/h200/global_checker_intersection.md) · `lower/h200/global_checker_intersection.md`
- [Coupled corner and edge projections](../../lower/h200/global_checker_joint_distance.md) · `lower/h200/global_checker_joint_distance.md`
- [Bounded symbolic reachability experiment](../../lower/h200/global_checker_mdd.md) · `lower/h200/global_checker_mdd.md`
- [Three-turn middle fibres](../../lower/h200/global_checker_middle3.md) · `lower/h200/global_checker_middle3.md`
- [Capacity of one-turn middle fibres](../../lower/h200/global_checker_middle_cosets.md) · `lower/h200/global_checker_middle_cosets.md`
- [Multiple arrivals in one checkerboard block](../../lower/h200/global_checker_multi_arrival.md) · `lower/h200/global_checker_multi_arrival.md`
- [Capacity cuts for overlapping owner inventories](../../lower/h200/global_checker_owner_flow.md) · `lower/h200/global_checker_owner_flow.md`
- [Pooled families in the global schedule](../../lower/h200/global_checker_pooled_schedule.md) · `lower/h200/global_checker_pooled_schedule.md`
- [Exact short-scramble identity census](../../lower/h200/global_checker_shortlex_census.md) · `lower/h200/global_checker_shortlex_census.md`
- [Target-owned checkerboard coverage pilot](../../lower/h200/global_checker_target_ownership.md) · `lower/h200/global_checker_target_ownership.md`
- [Two-turn middle runs](../../lower/h200/global_checker_two_middle.md) · `lower/h200/global_checker_two_middle.md`
- [Reusing solutions across FTO families](../../lower/h200/GLOBAL_GAPS.md) · `lower/h200/GLOBAL_GAPS.md`
- [Can short FTO solutions share a checkpoint?](../../lower/h200/GLOBAL_GATE.md) · `lower/h200/GLOBAL_GATE.md`
- [Sharing the search between inverse scrambles](../../lower/h200/GLOBAL_INVERSE.md) · `lower/h200/GLOBAL_INVERSE.md`
- [Where inversion stops helping](../../lower/h200/GLOBAL_PAIR_TYPES.md) · `lower/h200/GLOBAL_PAIR_TYPES.md`
- [How much can a short first phase remove?](../../lower/h200/GLOBAL_PROJECTION.md) · `lower/h200/GLOBAL_PROJECTION.md`
- [Short solutions when the edges and centers are solved](../../lower/h200/GLOBAL_RETURNS.md) · `lower/h200/GLOBAL_RETURNS.md`
- [Shared search CPU experiments](../../lower/h200/global_speed_notes.md) · `lower/h200/global_speed_notes.md`

<a id="topic-11"></a>

## Implementation guides and earlier workflows

- [CPU repeated-edge ownership test](../../docs/a40-sustained/REPEATED-EDGE.md) · `docs/a40-sustained/REPEATED-EDGE.md`
- [FTO Solver App Handoff Report](../../docs/app-handoff-report.md) · `docs/app-handoff-report.md`
- [Architecture](../../docs/architecture.md) · `docs/architecture.md`
- [Artifacts And Handoff](../../docs/artifacts.md) · `docs/artifacts.md`
- [Cloud GPU VM Setup](../../docs/cloud-gpu-vm-setup.md) · `docs/cloud-gpu-vm-setup.md`
- [FTO Case Verification Strategy](../../docs/fto-case-verification-strategy.md) · `docs/fto-case-verification-strategy.md`
- [Regular FTO research chronology](../../docs/GOD-NUMBER-RESEARCH-CHRONOLOGY.md) · `docs/GOD-NUMBER-RESEARCH-CHRONOLOGY.md`
- [GPU Candidate Search](../../docs/gpu-candidate-search.md) · `docs/gpu-candidate-search.md`
- [Lower 22 Readiness Checklist](../../docs/lower22-readiness-checklist.md) · `docs/lower22-readiness-checklist.md`
- [Orbit-Based Strategy](../../docs/orbit-based-strategy.md) · `docs/orbit-based-strategy.md`
- [Progress Ledger](../../docs/progress.md) · `docs/progress.md`
- [Proof Strategy](../../docs/proof-strategy.md) · `docs/proof-strategy.md`
- [Documentation](../../docs/README.md) · `docs/README.md`
- [Build and run the native FTO tools](../../docs/worker.md) · `docs/worker.md`
- [Workflows](../../docs/workflows.md) · `docs/workflows.md`
- [Native engine and worker tools](../../native/README.md) · `native/README.md`

<a id="topic-12"></a>

## Independent review and follow-ups

- [A cost-directed six-run join for two regular FTO bodies](../../docs/review/family-here/README.md) · `docs/review/family-here/README.md`
- [Removing the entire B03 symmetry orbit from the 21-turn obligation](../../docs/review/followup/B03_PATCH.md) · `docs/review/followup/B03_PATCH.md`
- [The second control for the fixed-side test](../../docs/review/followup/BOUNDARY.md) · `docs/review/followup/BOUNDARY.md`
- [Shorter center corrections from the existing three-cycle certificates](../../docs/review/followup/CENTER_BRIDGE.md) · `docs/review/followup/CENTER_BRIDGE.md`
- [Variable anchors with arbitrary exits and one checkerboard action charged eleven](../../docs/review/followup/INSERTED_RUN.md) · `docs/review/followup/INSERTED_RUN.md`
- [Exact union of full B orbits with five- to ten-turn heads](../../docs/review/followup/PROJECTED_PACK.md) · `docs/review/followup/PROJECTED_PACK.md`
- [A large part of any solution catalogue must switch checkerboards often](../../docs/review/followup/SHORT_RUNS.md) · `docs/review/followup/SHORT_RUNS.md`
- [How long must the head be before a final checkerboard run?](../../docs/review/followup/TERMINAL.md) · `docs/review/followup/TERMINAL.md`
- [A majority of each slice needs a long head and a short terminal run](../../docs/review/followup/TERMINAL_PRICES.md) · `docs/review/followup/TERMINAL_PRICES.md`
- [A lower bound on uniform center-pair source obligations](../../docs/review/followup/UNIFORM_CENTER_FLOOR.md) · `docs/review/followup/UNIFORM_CENTER_FLOOR.md`
- [A ceiling for eight checkerboard runs](../../docs/review/global-here/README.md) · `docs/review/global-here/README.md`
- [Reproducing the review](../../docs/review/REPRODUCE.md) · `docs/review/REPRODUCE.md`
- [Regular FTO · where a proof of 23 could come from](../../docs/review/REVIEW.md) · `docs/review/REVIEW.md`
- [The 24 selected FTO slices have unavoidable entrances](../../docs/review/upper-here/README.md) · `docs/review/upper-here/README.md`

<a id="topic-13"></a>

## Lower bounds, models and native search

- [Face-Turning Octahedron lower-bound verification](../../lower/FTO-LOWER-VERIFICATION.md) · `lower/FTO-LOWER-VERIFICATION.md`
- [A four-hour lower-bound experiment](../../lower/h200/ATTEMPT.md) · `lower/h200/ATTEMPT.md`
- [Balanced centre indexing](../../lower/h200/balanced-index.md) · `lower/h200/balanced-index.md`
- [Body and position census](../../lower/h200/BODY_CENSUS.md) · `lower/h200/BODY_CENSUS.md`
- [Commuting cuts of solution scrambles](../../lower/h200/commuting_cut.md) · `lower/h200/commuting_cut.md`
- [Compact receipt backup](../../lower/h200/COMPACT_RECEIPTS.md) · `lower/h200/COMPACT_RECEIPTS.md`
- [Coupled corner, edge and centre-colour projection](../../lower/h200/corner_edge_colour_pattern.md) · `lower/h200/corner_edge_colour_pattern.md`
- [Counting distances](../../lower/h200/DISTANCE_COUNTS.md) · `lower/h200/DISTANCE_COUNTS.md`
- [Checking both ends of a 23-turn scramble](../../lower/h200/EXTEND23.md) · `lower/h200/EXTEND23.md`
- [Lower-bound family search](../../lower/h200/FLEET.md) · `lower/h200/FLEET.md`
- [Interior insertion pilot](../../lower/h200/interior_neighbor.md) · `lower/h200/interior_neighbor.md`
- [Radius 11 on A100 80 GB and A40 or L40S 48 GB](../../lower/h200/MIDRANGE.md) · `lower/h200/MIDRANGE.md`
- [A Lean check for every complete family](../../lower/h200/ORBIT_FEED.md) · `lower/h200/ORBIT_FEED.md`
- [Lifting priced bridges to entire suffix families](../../lower/h200/PrefixTripleDomination.md) · `lower/h200/PrefixTripleDomination.md`
- [Labelled identities for the bounded prefix/triple gate](../../lower/h200/PrefixTripleWordRules.md) · `lower/h200/PrefixTripleWordRules.md`
- [Priced full-slice residual gate](../../lower/h200/ProjectedResidualGate.md) · `lower/h200/ProjectedResidualGate.md`
- [A shared search for 11,520 regular FTO positions](../../lower/h200/README.md) · `lower/h200/README.md`
- [Reduction experiments and scope](../../lower/h200/REDUCTIONS.md) · `lower/h200/REDUCTIONS.md`
- [Short-scramble identities as a positive-only neighbor search](../../lower/h200/shortlex_neighbor.md) · `lower/h200/shortlex_neighbor.md`
- [Deciding a distance bound for one regular FTO position](../../lower/h200/single_target.md) · `lower/h200/single_target.md`
- [Run-count capacity checks](../../lower/h200/structural-run-veto/README.md) · `lower/h200/structural-run-veto/README.md`
- [Faster searches for a 24-turn candidate](../../lower/h200/TARGET_OPTIMIZATION.md) · `lower/h200/TARGET_OPTIMIZATION.md`
- [Restricted square search for the solved-body six-corner twist](../../lower/h200/twist_alt.md) · `lower/h200/twist_alt.md`
- [Orienting the central turn of a 23-turn six-corner twist search](../../lower/h200/twist_middle.md) · `lower/h200/twist_middle.md`
- [Projected screening of the twist ball](../../lower/h200/twist_project.md) · `lower/h200/twist_project.md`
- [Probing from the smaller midpoint bucket](../../lower/h200/twist_smaller.md) · `lower/h200/twist_smaller.md`
- [What Lean checks for the lower-bound search](../../lower/LEAN.md) · `lower/LEAN.md`
- [Lower bounds](../../lower/README.md) · `lower/README.md`

<a id="topic-14"></a>

## Original proposals

- [ideas](../../docs/history/ideas.md) · `docs/history/ideas.md`
- [research](../../docs/history/research.md) · `docs/history/research.md`
- [research2](../../docs/history/research2.md) · `docs/history/research2.md`

<a id="topic-15"></a>

## Proof of distance 23

- [The distance argument](../../lower/proof23/argument.md) · `lower/proof23/argument.md`
- [Regular FTO verification package](../../lower/proof23/README.md) · `lower/proof23/README.md`
- [Two regular FTO positions at distance 23](../../lower/proof23/RESULT.md) · `lower/proof23/RESULT.md`

<a id="topic-16"></a>

## Recorded experiments and replay notes

- [Family 1408 partial checkpoint](../../lower/h200/results/1408/README.md) · `lower/h200/results/1408/README.md`
- [Complementary appended regions](../../lower/h200/results/append-region-v1/README.md) · `lower/h200/results/append-region-v1/README.md`
- [Axis body 21](../../lower/h200/results/axis21/README.md) · `lower/h200/results/axis21/README.md`
- [Depth-23 cost estimate for regular FTO](../../lower/h200/results/bench/README.md) · `lower/h200/results/bench/README.md`
- [Three mixed-body candidates](../../lower/h200/results/candidates/README.md) · `lower/h200/results/candidates/README.md`
- [Center-only short actions](../../lower/h200/results/center-kernel-v1/README.md) · `lower/h200/results/center-kernel-v1/README.md`
- [Balanced corner/palette checkpoint capacity](../../lower/h200/results/checkpoint-capacity-v1/README.md) · `lower/h200/results/checkpoint-capacity-v1/README.md`
- [Compact costed corner fibres](../../lower/h200/results/corner-codec-v1/README.md) · `lower/h200/results/corner-codec-v1/README.md`
- [Corner and edge projection](../../lower/h200/results/corner-edge-quotient-v1/README.md) · `lower/h200/results/corner-edge-quotient-v1/README.md`
- [Joint corner and centre-palette distance gate](../../lower/h200/results/corner-palette-v1/README.md) · `lower/h200/results/corner-palette-v1/README.md`
- [Cross-side single-colour projections](../../lower/h200/results/cross-palette-v1/README.md) · `lower/h200/results/cross-palette-v1/README.md`
- [Capacity obstruction for the selected edge-factor architecture](../../lower/h200/results/edge-capacity-v1/README.md) · `lower/h200/results/edge-capacity-v1/README.md`
- [Edge-fibre and corner union, constructive ≤23](../../lower/h200/results/edge-fibre-v1/README.md) · `lower/h200/results/edge-fibre-v1/README.md`
- [Short edge corrections and conjugation](../../lower/h200/results/edge-kernel-v1/README.md) · `lower/h200/results/edge-kernel-v1/README.md`
- [A40 repeat benchmark](../../lower/h200/results/family-wave/strip/a40.md) · `lower/h200/results/family-wave/strip/a40.md`
- [One-turn transfer control](../../lower/h200/results/free-body-0198465b32a7/NEIGHBORS.md) · `lower/h200/results/free-body-0198465b32a7/NEIGHBORS.md`
- [Free-body certificate 0198465b32a7](../../lower/h200/results/free-body-0198465b32a7/README.md) · `lower/h200/results/free-body-0198465b32a7/README.md`
- [Fixed B, ordinary 184 development draws](../../lower/h200/results/global-ordinary184/README.md) · `lower/h200/results/global-ordinary184/README.md`
- [A fixed edge that defeats two interruptions on either side](../../lower/h200/results/global-ordinary184/reverse.md) · `lower/h200/results/global-ordinary184/reverse.md`
- [Dense handoff](../../lower/h200/results/global-reverse3/dense11/README.md) · `lower/h200/results/global-reverse3/dense11/README.md`
- [Eight neighbouring families on 63142750a89b](../../lower/h200/results/global-reverse3/dense15/final54/README.md) · `lower/h200/results/global-reverse3/dense15/final54/README.md`
- [Forward random-access pilot](../../lower/h200/results/global-reverse3/dense15/forward-codec.md) · `lower/h200/results/global-reverse3/dense15/forward-codec.md`
- [Chained projected replacements](../../lower/h200/results/global-reverse3/dense15/projected-refill/both8/README.md) · `lower/h200/results/global-reverse3/dense15/projected-refill/both8/README.md`
- [Full alternative opening pool at 809 fixed cuts](../../lower/h200/results/global-reverse3/dense15/projected-refill/middle/all/README.md) · `lower/h200/results/global-reverse3/dense15/projected-refill/middle/all/README.md`
- [Reusing shared middle paths with alternative eight-turn openings](../../lower/h200/results/global-reverse3/dense15/projected-refill/middle/heads/README.md) · `lower/h200/results/global-reverse3/dense15/projected-refill/middle/heads/README.md`
- [Shared middle segments on the frozen fixed-edge projection](../../lower/h200/results/global-reverse3/dense15/projected-refill/middle/README.md) · `lower/h200/results/global-reverse3/dense15/projected-refill/middle/README.md`
- [Reusing projected prefixes on 6,722 frozen forward seeds](../../lower/h200/results/global-reverse3/dense15/projected-refill/README.md) · `lower/h200/results/global-reverse3/dense15/projected-refill/README.md`
- [Final reciprocal sweep and neighbour 3](../../lower/h200/results/global-reverse3/dense15/README.md) · `lower/h200/results/global-reverse3/dense15/README.md`
- [Batch recovery from saved job boundaries](../../lower/h200/results/global-reverse3/dense15/recover6722/README.md) · `lower/h200/results/global-reverse3/dense15/recover6722/README.md`
- [Family 1 and independent repairs to family 8](../../lower/h200/results/global-reverse3/dense15/repair1/README.md) · `lower/h200/results/global-reverse3/dense15/repair1/README.md`
- [README](../../lower/h200/results/global-reverse3/dense15/repair4/README.md) · `lower/h200/results/global-reverse3/dense15/repair4/README.md`
- [Family 5 and projected sharing control](../../lower/h200/results/global-reverse3/dense15/repair5/README.md) · `lower/h200/results/global-reverse3/dense15/repair5/README.md`
- [Family 7 and first-pass residual sharing](../../lower/h200/results/global-reverse3/dense15/repair7/README.md) · `lower/h200/results/global-reverse3/dense15/repair7/README.md`
- [README](../../lower/h200/results/global-reverse3/dense15/repair8/README.md) · `lower/h200/results/global-reverse3/dense15/repair8/README.md`
- [Sparse first-hit references](../../lower/h200/results/global-reverse3/dense15/stream-ids.md) · `lower/h200/results/global-reverse3/dense15/stream-ids.md`
- [Inverse projected routes after first move 3](../../lower/h200/results/global-reverse3/eight-inverse-prices/README.md) · `lower/h200/results/global-reverse3/eight-inverse-prices/README.md`
- [Forward batch 12, appended after 78](../../lower/h200/results/global-reverse3/eight-merge12/README.md) · `lower/h200/results/global-reverse3/eight-merge12/README.md`
- [Complete first-move sweep for the selected forward construction](../../lower/h200/results/global-reverse3/eight-merge16/README.md) · `lower/h200/results/global-reverse3/eight-merge16/README.md`
- [Directed openings 7, 8 and reciprocal 3](../../lower/h200/results/global-reverse3/eight-merge78/README.md) · `lower/h200/results/global-reverse3/eight-merge78/README.md`
- [Remaining forward prices after 0 3 6 4 7 8 1 2](../../lower/h200/results/global-reverse3/eight-prices/README.md) · `lower/h200/results/global-reverse3/eight-prices/README.md`
- [One directed opening slice](../../lower/h200/results/global-reverse3/eight0/README.md) · `lower/h200/results/global-reverse3/eight0/README.md`
- [Complete 63142750a89b body](../../lower/h200/results/global-reverse3/four/README.md) · `lower/h200/results/global-reverse3/four/README.md`
- [Reciprocal eight-turn panel audit](../../lower/h200/results/global-reverse3/inverse8.md) · `lower/h200/results/global-reverse3/inverse8.md`
- [Eight neighbouring active palettes under one shared lookup](../../lower/h200/results/global-reverse3/panel.md) · `lower/h200/results/global-reverse3/panel.md`
- [Three interruptions on the 63142750a89b edge](../../lower/h200/results/global-reverse3/README.md) · `lower/h200/results/global-reverse3/README.md`
- [Move seven, original body only](../../lower/h200/results/global-reverse3/seven/README.md) · `lower/h200/results/global-reverse3/seven/README.md`
- [Exact four-factor decision diagram probe](../../lower/h200/results/mdd-probe-v1/README.md) · `lower/h200/results/mdd-probe-v1/README.md`
- [Nested invariant projections, constructive ≤23 pilot](../../lower/h200/results/nested-factors-v1/README.md) · `lower/h200/results/nested-factors-v1/README.md`
- [Outer moves and inverse scrambles](../../lower/h200/results/outer-move-v1/README.md) · `lower/h200/results/outer-move-v1/README.md`
- [Runpod Secure A40 benchmark](../../lower/h200/results/runpod-a40/README.md) · `lower/h200/results/runpod-a40/README.md`
- [4090 retry authorization and evidence](../../lower/h200/results/target-4090-trial/authorization.md) · `lower/h200/results/target-4090-trial/authorization.md`

<a id="topic-17"></a>

## Repeated edges and overlap

- [Repeated-edge A40 benchmark, v2](../../lower/h200/repeated_edge/BENCHMARK-V2.md) · `lower/h200/repeated_edge/BENCHMARK-V2.md`
- [Repeated-edge benchmark protocol](../../lower/h200/repeated_edge/BENCHMARK.md) · `lower/h200/repeated_edge/BENCHMARK.md`
- [Corner/edge join with center correction](../../lower/h200/repeated_edge/CENTER-JOIN-PILOT.md) · `lower/h200/repeated_edge/CENTER-JOIN-PILOT.md`
- [Capacity of a single-checkerboard finish](../../lower/h200/repeated_edge/CHECKER-CAPACITY.md) · `lower/h200/repeated_edge/CHECKER-CAPACITY.md`
- [Cross-body midpoint splicing](../../lower/h200/repeated_edge/CROSS-BODY.md) · `lower/h200/repeated_edge/CROSS-BODY.md`
- [Shared cross-palette filtering](../../lower/h200/repeated_edge/CROSS-PALETTE-BATCH.md) · `lower/h200/repeated_edge/CROSS-PALETTE-BATCH.md`
- [Edge-first canonical keys](../../lower/h200/repeated_edge/EDGE-FIRST.md) · `lower/h200/repeated_edge/EDGE-FIRST.md`
- [Full-edge projection pilot](../../lower/h200/repeated_edge/EDGE-FULL-PILOT.md) · `lower/h200/repeated_edge/EDGE-FULL-PILOT.md`
- [Eight-edge projection pilot](../../lower/h200/repeated_edge/EDGE-SUBSET-PILOT.md) · `lower/h200/repeated_edge/EDGE-SUBSET-PILOT.md`
- [Feasibility checkpoint](../../lower/h200/repeated_edge/FEASIBILITY-20270101.md) · `lower/h200/repeated_edge/FEASIBILITY-20270101.md`
- [Selected fibre target tests](../../lower/h200/repeated_edge/FIBRE_TARGETS.md) · `lower/h200/repeated_edge/FIBRE_TARGETS.md`
- [Cost interpretation of the comparison](../../lower/h200/repeated_edge/GPU-COMPARE-COSTS.md) · `lower/h200/repeated_edge/GPU-COMPARE-COSTS.md`
- [Runpod GPU comparison](../../lower/h200/repeated_edge/GPU-COMPARE.md) · `lower/h200/repeated_edge/GPU-COMPARE.md`
- [Joint corner and palette gate on archived prefixes](../../lower/h200/repeated_edge/JOINT-PALETTE-REAL.md) · `lower/h200/repeated_edge/JOINT-PALETTE-REAL.md`
- [Exact centre-orbit filtering](../../lower/h200/repeated_edge/LOCAL-CENTER-ORBIT.md) · `lower/h200/repeated_edge/LOCAL-CENTER-ORBIT.md`
- [Validated replay tables and selective preparation](../../lower/h200/repeated_edge/LOCAL-FAST-REPLAY.md) · `lower/h200/repeated_edge/LOCAL-FAST-REPLAY.md`
- [Indexed pooled transfers and fast seed verification](../../lower/h200/repeated_edge/LOCAL-INDEXED130.md) · `lower/h200/repeated_edge/LOCAL-INDEXED130.md`
- [Conditional pooled transfer schedule](../../lower/h200/repeated_edge/LOCAL-POOLED-CLOSURE.md) · `lower/h200/repeated_edge/LOCAL-POOLED-CLOSURE.md`
- [Batched partial prefix transfers](../../lower/h200/repeated_edge/LOCAL-PREFIX-MASKS.md) · `lower/h200/repeated_edge/LOCAL-PREFIX-MASKS.md`
- [Source-bundle scheduling on held-out windows](../../lower/h200/repeated_edge/LOCAL-SOURCE-BUNDLES.md) · `lower/h200/repeated_edge/LOCAL-SOURCE-BUNDLES.md`
- [Batched dual-model replay](../../lower/h200/repeated_edge/LOCAL-V10.md) · `lower/h200/repeated_edge/LOCAL-V10.md`
- [Reusing generated source lists across batches](../../lower/h200/repeated_edge/LOCAL-V11.md) · `lower/h200/repeated_edge/LOCAL-V11.md`
- [Joint centre and edge pruning](../../lower/h200/repeated_edge/LOCAL-V12.md) · `lower/h200/repeated_edge/LOCAL-V12.md`
- [Composed replay experiments](../../lower/h200/repeated_edge/LOCAL-V13.md) · `lower/h200/repeated_edge/LOCAL-V13.md`
- [Inverse physical replay](../../lower/h200/repeated_edge/LOCAL-V14.md) · `lower/h200/repeated_edge/LOCAL-V14.md`
- [Token frontier snapshot](../../lower/h200/repeated_edge/LOCAL-V15.md) · `lower/h200/repeated_edge/LOCAL-V15.md`
- [Sharing token reconstruction across jobs](../../lower/h200/repeated_edge/LOCAL-V16.md) · `lower/h200/repeated_edge/LOCAL-V16.md`
- [Composing token relabellings](../../lower/h200/repeated_edge/LOCAL-V20.md) · `lower/h200/repeated_edge/LOCAL-V20.md`
- [Native batch quotienting](../../lower/h200/repeated_edge/LOCAL-V21.md) · `lower/h200/repeated_edge/LOCAL-V21.md`
- [Checked compact frontier startup](../../lower/h200/repeated_edge/LOCAL-V22.md) · `lower/h200/repeated_edge/LOCAL-V22.md`
- [Local source and replay experiments](../../lower/h200/repeated_edge/LOCAL-V3.md) · `lower/h200/repeated_edge/LOCAL-V3.md`
- [Inverse-scramble inventory](../../lower/h200/repeated_edge/LOCAL-V4.md) · `lower/h200/repeated_edge/LOCAL-V4.md`
- [Shared-source CPU scan and parallel replay](../../lower/h200/repeated_edge/LOCAL-V5.md) · `lower/h200/repeated_edge/LOCAL-V5.md`
- [Local research V6: replacing parts of known scrambles](../../lower/h200/repeated_edge/LOCAL-V6.md) · `lower/h200/repeated_edge/LOCAL-V6.md`
- [Local research V7: joining independently verified paths](../../lower/h200/repeated_edge/LOCAL-V7.md) · `lower/h200/repeated_edge/LOCAL-V7.md`
- [Batched scanner preflight](../../lower/h200/repeated_edge/LOCAL-V8.md) · `lower/h200/repeated_edge/LOCAL-V8.md`
- [Ratio and common-move mask pilot](../../lower/h200/repeated_edge/RATIO-MASK-PILOT.md) · `lower/h200/repeated_edge/RATIO-MASK-PILOT.md`
- [Optional ARM64 dual replay](../../lower/h200/repeated_edge/SIMD-REPLAY.md) · `lower/h200/repeated_edge/SIMD-REPLAY.md`
- [Bounded target search](../../lower/h200/repeated_edge/target_trial/README.md) · `lower/h200/repeated_edge/target_trial/README.md`

<a id="topic-18"></a>

## Search history and timing

- [Evidence and replay guide](../../docs/road-to-23/evidence.md) · `docs/road-to-23/evidence.md`
- [The road to 23 on the Face-Turning Octahedron](../../docs/road-to-23/README.md) · `docs/road-to-23/README.md`

<a id="topic-19"></a>

## Six-axis and six-run constructions

- [Order-six targets from threefold rotation](../../lower/h200/six_alternate.md) · `lower/h200/six_alternate.md`
- [Checking a pair or two pairs through 23 by opposite-axis joins](../../lower/h200/six_axis_engine.md) · `lower/h200/six_axis_engine.md`
- [Counting short solutions using two checkerboard subgroups](../../lower/h200/six_axis_volume.md) · `lower/h200/six_axis_volume.md`
- [Shared right-side searches over a lifted shell](../../lower/h200/six_generic.md) · `lower/h200/six_generic.md`
- [First-hit throughput for generic palettes](../../lower/h200/six_generic_speed.md) · `lower/h200/six_generic_speed.md`
- [Reversible half-orbit graph](../../lower/h200/six_half.md) · `lower/h200/six_half.md`
- [Pruning K0 extensions for a shortest-path check](../../lower/h200/six_half_prune.md) · `lower/h200/six_half_prune.md`
- [Which inverse checks can be shared?](../../lower/h200/six_inverse_count.md) · `lower/h200/six_inverse_count.md`
- [Preserving mixed center assignments](../../lower/h200/six_lifted_shell.md) · `lower/h200/six_lifted_shell.md`
- [Mixed-center batching benchmark](../../lower/h200/six_mixed_batch.md) · `lower/h200/six_mixed_batch.md`
- [Mixed-center 11 + 12 sampler](../../lower/h200/six_multi.md) · `lower/h200/six_multi.md`
- [Finding order-six witnesses by central inversion](../../lower/h200/six_pair_search.md) · `lower/h200/six_pair_search.md`
- [Whole-axis meeting for 31 and 32](../../lower/h200/six_prune.md) · `lower/h200/six_prune.md`
- [Checking order-six candidates on a CPU](../../lower/h200/SIX_SAMPLES.md) · `lower/h200/SIX_SAMPLES.md`
- [One translated ball lookup for cases 31 and 32](../../lower/h200/six_supergroup.md) · `lower/h200/six_supergroup.md`
- [Weighted products of rotation-preserving blocks](../../lower/h200/six_triples.md) · `lower/h200/six_triples.md`

<a id="topic-20"></a>

## Two-run coverage and uniform transfers

- [Costed two-run coverage and edge-preserving transport](../../lower/h200/overnight-guided-two-run/README.md) · `lower/h200/overnight-guided-two-run/README.md`

<a id="topic-21"></a>

## Upper bounds and shorter catalogues

- [Can two hexagons prune a 23-turn FTO search?](../../upper/blocks24/PRUNING.md) · `upper/blocks24/PRUNING.md`
- [Two hexagons and larger checkerboard subgroups on regular FTO](../../upper/blocks24/README.md) · `upper/blocks24/README.md`
- [How far the saved FTO solutions take us](../../upper/CORNER_TAIL.md) · `upper/CORNER_TAIL.md`
- [Do hard upper-bound cases lead to optimal 24-turn FTO positions?](../../upper/enrichment24/README.md) · `upper/enrichment24/README.md`
- [Cancellations in the FTO search for 31](../../upper/fmc31/README.md) · `upper/fmc31/README.md`
- [God's number for the Face-Turning Octahedron is at most 32](../../upper/FTO-32.md) · `upper/FTO-32.md`
- [A 22-turn finish for every lift of label 8](../../upper/LABEL_EIGHT.md) · `upper/LABEL_EIGHT.md`
- [Literature for the 32-move FTO problem](../../upper/LITERATURE.md) · `upper/LITERATURE.md`
- [FTO in 31 turns · how far to search each finish](../../upper/LONG31.md) · `upper/LONG31.md`
- [Two counts for the 32-turn question](../../upper/MASS.md) · `upper/MASS.md`
- [FTO in 31 turns · a plan for one H200](../../upper/MIXED31.md) · `upper/MIXED31.md`
- [A computer-assisted upper bound of 32](../../upper/README.md) · `upper/README.md`
- [How much of FTO fits in 29, 30 or 31 turns?](../../upper/REPAIR.md) · `upper/REPAIR.md`
- [Reproducing the upper-bound work](../../upper/REPRODUCE.md) · `upper/REPRODUCE.md`
- [Run records](../../upper/results/README.md) · `upper/results/README.md`
- [Ten turns to the short family](../../upper/SHORT_ENTRANCES.md) · `upper/SHORT_ENTRANCES.md`
- [Regular FTO can be solved in at most 32 face turns](../../upper/STATUS.md) · `upper/STATUS.md`
- [Testing 29-turn strategies for the Face-Turning Octahedron](../../upper/STRETCH29.md) · `upper/STRETCH29.md`
- [A 30-turn search on the original catalogue](../../upper/THIRTY.md) · `upper/THIRTY.md`
- [What we can prove in 31 moves](../../upper/THIRTY_ONE.md) · `upper/THIRTY_ONE.md`
- [One comparison for all 81 edge lifts](../../upper/UNIFORM.md) · `upper/UNIFORM.md`
- [Counting starts covered by a partial uniform run](../../upper/UNIFORM_MASS.md) · `upper/UNIFORM_MASS.md`
- [Refining the single-side comparison](../../upper/UNIFORM_REFINE.md) · `upper/UNIFORM_REFINE.md`
