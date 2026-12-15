# Reading ledger

Full main paper: 13 physical pages, all850 extracted lines including references. All9figures and2tables inspected as rendered document pages3,4,5,6,8,9,10,11. Repository appendix:2pages; extracted161lines have damaged symbol encodings, so both full rendered pages were read, including Figure10/11 and proxy-generation/check discussion.

Pinned ARTEMIS9d809bbc95aa55692496c9e7486c65dfc2615d44. Read readme.txt completely; dist_trace.py lines1–710 completely (cache, pair relations, partial-order-guided trace search, partitioning, mask conversion). Lines711–1503 and LLM/proxy-generation/evaluation notebooks not yet reviewed or executed. spot_utils.py126lines and automaton_utils.py41lines fully read. nusmv_utils.py1–100and126–144read; remainder unreviewed. No license found; keep upstream-source private and exclude it from any public release.

Paper §6.2 explicitly handles mutually exclusive specifications, whose best elimination is one. Do not claim that behavior is a newly discovered bug. The new direction compares one-step balance with exact look-ahead query trees on small authored LTL candidate sets. At the end of intake no study cohort or result existed; see the later frozen protocol and first results for execution.

Backend boundary: a prospective adapter loads unchanged function definitions from dist_trace.py through get_mask_from_trace, omitting imports into the full LLM pipeline. Source search unconditionally changes to its NuSMV callback path; the callback will be served by a documented Spot2.16 facade with complete ultimately-periodic witnesses. Thus this tests the released guided-search functions with a different exact LTL oracle backend, not the original nuXmv fallback timing or full ARTEMIS evaluation. Use bmc_k=None for this unbounded semantic study; no paper length20 reproduction claim. All oracle/source hashes and package versions must be recorded.

The isolated environment uses Python3.11.18/Spot2.16/NumPy2.4.6, differing from originalPython3.9.21. Installed only inside the intake tooling directory. No LLMAPI keys, Gmail, model inference or MPS are used.
