# Look-ahead adds a reference planner, not a primary-set gain

The frozen first run completed all 16 authored candidate sets without an execution failure. Fifteen structural sets form the primary comparison. One separately declared analytic example illustrates a known distinction between one-step balance and whole-tree depth; it is excluded from the primary result.

## Primary finding

The offline exact look-ahead planner **ties the released guided search on all 15 primary cases**. Mean worst-case questions saved is zero. There is no measured primary-set improvement to claim.

The ordinary exhaustive one-step greedy control also has the same depths on these primary cases. Nested, temporal, response and window families need two or three worst-case questions at these sizes. Mutually exclusive families need three, five and seven questions for four, six and eight candidates. The paper explicitly discusses this inability to obtain balanced splits for mutually exclusive candidates; it is not a newly discovered bug.

## A constructed local/global distinction

The separately authored eight-candidate diagnostic has exactly four feasible acceptance masks: 15, 178, 212 and 232. It was designed and declared before execution. Both the actual source-guided policy and the ordinary greedy control take four worst-case questions; look-ahead takes three.

This is a known decision-tree mechanism: two questions can have equally balanced immediate splits but leave different future query opportunities. The example demonstrates the extension on legal initial-state LTL formulas. It is not a discovered natural-data gain or evidence that ARTEMIS's immediate objective is implemented incorrectly. The independent audit found **zero immediate-objective shortfalls** in the source policy's recorded choices.

## Evidence and cost

The run queried all 1,936 candidate truth patterns across the 16 cases using unbounded LTL semantics. It retained 245 satisfiable patterns with concrete ultimately-periodic witnesses; remaining patterns were declared unsatisfiable by Spot 2.16. The source-guided trees made 3,562 recorded callback queries. The exact planner therefore uses expensive complete offline semantic information, rather than obtaining its query-depth guarantee for free.

The independent checker reconstructed all saved witness valuations using least/greatest fixed-point LTL semantics and checked 1,920 Bellman cells, the source trees and ordinary greedy trees. The Spot parser is shared, and Spot's UNSAT answers are trusted rather than independently proved. Exactness is conditional on the complete saved feasible-pattern inventory and the Spot oracle.

The first run took about 7.72 seconds summed across case workers on this shared machine. This is descriptive execution time, not an isolated performance comparison or evidence of measured human effort.

## Source and reproduction boundary

The baseline executes unchanged function definitions through get_mask_from_trace in the pinned ARTEMIS dist_trace.py. A documented facade serves the source's NuSMV callback interface with Spot 2.16 and complete lasso witnesses. It uses d=10, which is at least the candidate count, and bmc_k=None. The latter gives unbounded LTL semantics rather than reproducing the paper's length-20 configuration.

The full natural-language pipeline, generated translations, proxy-generation benchmarks, original nuXmv fallback and published accuracy/manual-effort claims were not rerun. Python 3.11.18 and NumPy 2.4.6 differ from the original environment. No source license was found, so original upstream code stays private; a public release may include source URLs/hashes and this project's own adapter, not bundled upstream bodies.

All candidate sets are authored and small. Families overlap and are not independent samples of real requirements. Standard minimax dynamic programming is not claimed as a new algorithm invention. Larger candidate sets, human uncertainty/errors, variable-length inspection cost and production safety certification remain outside this completed study.

## Useful application

A witness-planning desk can compare the saved review trees, show the concrete prefix and repeating cycle of each question, let a reviewer accept/reject or remain unsure, track surviving candidates, and export a source-linked record. It must distinguish the primary ties from the constructed example and show the complete-oracle cost.

A useful follow-up is to evaluate cost-aware or uncertainty-aware query planning on real generated candidate sets with expert reviewers. That work is proposed, not completed.
