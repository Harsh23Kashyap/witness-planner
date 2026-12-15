# Prospective distinguishing-query planning study

Freeze before the first cohort oracle/policy execution. Related work: ARTEMIS, Mendoza et al., ICSE2026. Target the released guided-search definitions in dist_trace.py through line710 at9d809bbc95aa55692496c9e7486c65dfc2615d44, with no function-body changes.

## Question

Compare one-step balanced distinguishing traces with an offline exact look-ahead decision-tree planner. The extension minimizes the worst-case number of accept/reject queries over the complete feasible truth-pattern universe for a small candidate set. It uses a standard minimax dynamic program, not a new algorithm invention. It does not evaluate natural-language translation or replace required expert review.

## Source and model-checker boundary

The adapter loads pinned source function/class AST definitions and supplies a documented Spot facade for the NuSMV callbacks. Source code unconditionally switches to that callback path; the facade uses Spot2.16 exact LTL satisfiability and completes ultimately-periodic witnesses over all case atomic propositions. This is a new backend configuration, not a run of the authors'nuXmv fallback or original length20benchmark. Use bmc_k=None, unbounded LTL semantics. Python3.11.18/NumPy2.4.6 differ from originalPython3.9.21. Source imports into the LLM pipeline are excluded. No model/API/Gmail/outreach use. No tracked source license was found; original source is private, with only URLs/hashes in any public release.

## Cases and controls

15 primary authored structural sets: nested, mutually exclusive, temporal, response and finite-window families, each with4/6/8candidates. Formula families overlap; this is a dependent diagnostic grid, not independently sampled requirements. One additional8candidate analytic local/global example has declared feasible masks15,178,212,232. It was designed before execution to illustrate a known decision-tree distinction and is excluded from the primary mean. Do not present it as a discovered natural-data gain.

All2^n truth patterns are queried using unbounded Spot semantics. Retain SAT/UNSAT outcomes; each SAT pattern saves a fully specified ultimately-periodic witness. Reject semantically equivalent candidate inputs as a first-attempt failure; no resampling or silent deduplication.

Controls: actual released guided search with d10(≥n), re-run at each reachable survivor set; a local exhaustive one-step greedy control over the same feasible patterns(tie lowest mask); offline minimax look-ahead over that same universe(tie lowest mask). Surviving-singleton depth is0. Each query must split both ways. Source masks and concrete witnesses must agree; preserve any failure.

Primary: mean per-case source worst-depth minus look-ahead worst-depth over the15primary sets. Report lower/tie/higher counts and all individual depths. Secondary: same against ordinary exhaustive greedy; query-universe acquisition cost(2^nchecks), source callback queries, computation time and complete feasible one-step elimination geometry. No population CI on the dependent grid. Separate the declared analytic example. Full look-ahead uses expensive offline complete semantic information; do not equate fewer simulated queries with lower end-to-end time or measured human effort.

## Checks and failure policy

Before freeze: only unused source adapter fixtures(a,Fb,Gc), independent lasso fixed-point fixtures and tiny abstract decision-mask planner fixtures. A BuDDy Python negation API mismatch was repaired in our adapter; original first fixture error retained, no upstream code modification or cohort tuning.

Execute one fresh process per case serially at nice15,300seconds timeout, no automatic retries, preserve first raw output/stdout/stderr/returncode/environment. Continue remaining cases after a failure; analyze only after all attempts are terminal. No inspecting partial outcomes or tuning inputs.

A separate verifier must reconstruct candidate truth on every saved SAT lasso using least/greatest fixed-point temporal semantics, and independently check every Bellman cell and policy tree from the complete saved pattern inventory. It does not independently prove Spot'sUNSAT claims: global-optimality evidence is conditional on Spot's semantic oracle and the exhaustive2^nquery coverage. A second Spot CLI pass can verify acquisition but is not an independent model-checking engine. No claimed theorem about all candidate sets, translation accuracy, safety certification or original benchmark speedups.

Application: replay an accept/reject review tree, inspect a concrete lasso and eliminated candidates, compare look-ahead and source strategies, see exact scope/losses/ties/oracle costs, and export a source-linked review. No live model or production configuration is sent/deployed.
