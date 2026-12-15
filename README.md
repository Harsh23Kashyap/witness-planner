# Witness Planner

An independent requirements-review desk related to Caroline Trippel and colleagues’ ARTEMIS work. Inspect a saved infinite behavior, accept or reject it, and see which candidate specifications remain. Compare the released immediate-balance search, ordinary one-step greedy and exact look-ahead planning. Notes and exported reviews stay local.

[Website](https://harsh23kashyap.github.io/witness-planner/) · [Paper](https://cs.stanford.edu/~trippel/pubs/mendoza_ICSE26.pdf)

The first frozen run contains 15 authored primary sets and one separately declared analytic example. Look-ahead ties the released search on **all 15 primary sets**. The analytic example needs three questions rather than four, by construction; it is excluded from the primary result. No natural-data improvement, human-effort reduction or translation-accuracy improvement is established.

The planner acquires the complete feasible truth-pattern universe first: 1,936 LTL checks, with 245 feasible-pattern witnesses. This can be exponentially expensive. All source choices meet their immediate-balance objective; the paper explicitly discusses cases where balanced splits cannot exist.

## Evidence and checks

- `PROTOCOL.md`, `FREEZE.json`: prospective preparation, committed privately at d298d2f before execution.
- `results/`: all 16 saved first results and the original analysis.
- `validate.py`: independent fixed-point lasso truth checks, tree reconstruction and 1,920 Bellman-cell checks. Spot supplies the parser and trusted UNSAT answers; this is not an independent proof-producing model checker.
- `validate_published.py`: 47 public scientific hashes and all application projections.
- `FINDINGS.md`, `SOURCE_READING.md`: full reading coverage, outcomes and limitations.

The baseline executes unchanged search definitions from ARTEMIS commit `9d809bbc95aa55692496c9e7486c65dfc2615d44`, with our Spot callback facade, d=10 and unbounded LTL. This differs from the original nuXmv fallback and length-20 configuration. LLM translation, original benchmark accuracy, human reviewers and original timing are not reproduced.

## Run the checks

Create the conda-forge environment in `environment.yml` with micromamba, then run in that environment:

```sh
python validate.py
python validate_published.py
python scripts/build_site.py
python -m http.server 8000 --directory _site
```

The workflow independently runs these saved-result checks on Linux before Pages deployment. Runtime files are an explicit allowlist; PDFs and private QA are excluded.

## Re-executing the source baseline

No tracked license was found in ARTEMIS. Its source is **not bundled** here. If authorized to use it, obtain the five files listed in `SOURCE_PIN.json` from that exact upstream commit into `upstream-source/`; verify every hash. The adapter requires the pinned `dist_trace.py` and `spot_utils.py`. Review `PROTOCOL.md` and `run_first.py` before executing in a fresh experiment directory. Do not overwrite the retained first results. Search-function bodies through line 710 are used; the rest of the original pipeline is unexecuted.

The underlying Spot library and bundled fonts retain their own licenses; font notices are in `site/fonts/`. No affiliation or endorsement is implied. Prospective-contact restrictions on the faculty homepage remain applicable.
