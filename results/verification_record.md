# Verification record

**Purpose:** what was checked, how, and against what. This is the evidence for the Verification component.
**Date:** 2026-12-01, updated 2026-12-02
**Status:** run and supervisor checks complete; the author's independent recomputation is complete and all 19 checks are marked pass; code reproduction was executed by the agent and all 19 computational outputs plus one code copy matched, and the author reviewed that evidence on 2026-12-02.

## 1. Checks recorded by each run

| Run | Check file | Rows | Result |
|---|---|---:|---|
| Supervised | `results/workflow/checks.csv` | 154 | 154 PASS |
| Supervised | `results/workflow/explanation_claims.csv` | 220 | 220 PASS |
| Autonomous | `results/autonomous/checks.csv` | 24 | 24 passed |

Both runs checked dataset membership, seed exclusion, duplicate handling, the fixed restrictions, feature completeness, and the raw-file hash. The supervised run additionally recomputed every numeric claim in its explanations from the source values.

## 2. Checks performed by the supervisor

| Check | Method | Result |
|---|---|---|
| Raw-row match, supervised | Re-read `data/raw/spotify_tracks.csv`, compared title, artists, album, duration, explicit, maximum popularity, and nine features for all 10 rows | 0 mismatches |
| Raw-row match, autonomous | Same method | 0 mismatches |
| Seed and artist exclusions | Set comparison against the three seed IDs, the alternate Wild Horses ID, and the three seed artists | 0 present in either playlist |
| Distinct tracks and artists | Counted unique IDs and primary artists | 10 / 10 in both |
| Distance recomputation, supervised | Rebuilt z-scores and the centroid from `feature_scaling.csv`, recomputed RMS distances | maximum difference 4.85 × 10⁻⁷ |
| Distance recomputation, autonomous | Rebuilt from `seed_centroid.csv` | maximum difference 2.2 × 10⁻¹⁶ |
| Autonomous pool replication | Rebuilt the cleaning pipeline from the raw file | 10,387 rows after the genre gate and 9,495 after duplicate collapse, both matching `row_counts.csv`; see section 4.1 |
| Merged-folder fidelity | SHA-256 of every file against the delivered copies | 22 and 16 files, 0 mismatched |
| Raw file integrity | SHA-256 before and after both runs | `B202FA…177BD`, unchanged |

Not done by the supervisor: a line-by-line audit of all 220 explanation claims. The supervisor checked their structure and a sample; the pass/fail column is the run's own recomputation.

## 3. Independent recomputation of the headline numbers

The author recomputed the headline numbers from the two original rating sheets, without the agent, and recorded them in `results/checkpoint4_verification_worksheet.csv` (V01–V19). The values were then compared with `results/checkpoint3_summary.csv` and, separately, recomputed by the supervisor from the same two sheets.

| Check | Author's value | Source | Match |
|---|---|---|---|
| V01–V02 supervised rows / blanks | 10 / 0 | `results/workflow/ratings_template.csv` | yes |
| V03–V04 autonomous rows / blanks | 10 / 0 | `results/autonomous/ratings_template.csv` | yes |
| V05 supervised fit sum | 44 | rating sheet | yes |
| V06 supervised mean fit | 4.4 | summary: 4.4 | yes |
| V07 autonomous fit sum | 35 | rating sheet | yes |
| V08 autonomous mean fit | 3.5 | summary: 3.5 | yes |
| V09 supervised keep count | 8 | rating sheet | yes |
| V10 supervised keep rate | 0.8 | summary: 0.8 | yes |
| V11 autonomous keep count | 4 | rating sheet | yes |
| V12 autonomous keep rate | 0.4 | summary: 0.4 | yes |
| V13 mean fit difference | 0.9 | 4.4 − 3.5 | yes |
| V14 keep difference | 40 pp | 0.8 − 0.4 | yes |
| V15 shared tracks | 5 | track_id intersection | yes |
| V16 shared mean fit | 4.4 | summary: 4.4 | yes |
| V17 supervised-only mean fit | 4.4 | summary: 4.4 | yes |
| V18 autonomous-only mean fit | 2.6 | summary: 2.6 | yes |
| V19 autonomous-only kept | 0 | summary: 0 | yes |

All 19 values match. The supervisor's independent recomputation from the two sheets also found the shared ratings and shared keep decisions identical across the two runs, which is the decomposition the analysis reports.

The author marked all 19 checks `pass` in the worksheet on 2026-12-02, after recomputing them independently. The worksheet is the author's, not the agent's: no cell was filled by the agent.

## 4. Reproduction of the saved code

**Executed by the agent on 2026-12-02, not by the author.** The author reviewed sections 4.1–4.3 and confirmed the pool counts and file-integrity counts on 2026-12-02. Execution remains attributed to the agent; the author's own contribution is the independent recomputation in section 3, recorded separately.

Method:

- Two separate disposable copies, one per run, at `%TEMP%\repro-2026-12-02\supervised` and `%TEMP%\repro-2026-12-02\autonomous`. Each is a full copy of the project excluding `.venv`, `.git`, and `__pycache__`.
- Paths inspected before execution. Every script derives `ROOT` from `Path(__file__).resolve().parents[1]` and writes only below `ROOT` (`results/...`, `data/derived/...`). No absolute paths appear in any script. The archived scripts were copied into `src/` inside each copy, because running them from `results/*/code/` would resolve `ROOT` to the run folder.
- The run's CSV outputs were deleted in each copy before execution, so every regenerated file was produced by the run rather than left over.
- `uv sync` in each copy: Python 3.15.2, pandas 3.1.1, matching the original run metadata.
- Commands: `02_build_candidate_pool.py`, `03_rank_candidates.py`, `04_select_playlist.py`, `05_validate_and_export.py` (supervised); `02_build_playlist.py` (autonomous).
- A SHA-256 manifest of the 74 files then in the project was taken before the runs. Section 4.2 states exactly what was rechecked afterwards.

Execution output:

- Supervised: `Checks: 154 total, 0 failed`; `Explanation claims: 220/220 passed`.
- Autonomous: `Checks: 24/24 passed`; final eligible pool 9,495 tracks.

### 4.1 The two autonomous pool counts

The two figures are different stages of the same run, not competing totals. Both come from `results/autonomous/row_counts.csv`:

| Stage in `row_counts.csv` | Before | After | Removed |
|---|---:|---:|---:|
| `keep rock-family catalogue genres` | 89,425 | **10,387** | 79,038 |
| `collapse duplicate entries` | 10,387 | **9,495** | 892 |

- **10,387** is the pool immediately after the genre gate, before duplicate collapse. It is the intermediate stage, not the final pool.
- **9,495** is the final eligible pool after collapsing entries that share title, primary artist, duration, and all 12 audio features. It is also reported in `results/autonomous/summary_metrics.csv` as `candidate_pool_after_exclusions_and_gates`.

The two reconcile exactly: 9,495 + 892 = 10,387. The 892 removed rows are the rows in `results/autonomous/duplicate_entries_collapsed.csv`, which has 892 data rows. Regeneration produced a pool file with 9,495 data rows, matching both figures.

The earlier supervisor note said "10,387 rows, matching `row_counts.csv`", which was true but referred to the intermediate stage and read like the final pool. It is corrected above and in section 2.

Comparison, SHA-256 of regenerated file against the preserved original. The full machine-readable table, with both hashes per file, is `results/checkpoint4_reproduction_hashes.csv`.

| Supervised output | Result |
|---|---|
| `candidate_pool_counts.csv` | match |
| `checks.csv` | match |
| `distance_drivers.csv` | match |
| `explanation_claims.csv` | match |
| `feature_scaling.csv` | match |
| `pool_genre_mix.csv` | match |
| `recommendations.csv` | match |
| `seed_title_match_review.csv` | match |
| `sensitivity_no_instrumentalness.csv` | match |
| `shortlist_15.csv` | match |
| `shortlist_skipped_same_family.csv` | match |

| Autonomous output | Result |
|---|---|
| `candidate_ranking_top50.csv` | match |
| `checks.csv` | match |
| `duplicate_entries_collapsed.csv` | match |
| `playlist_explanations.csv` | match |
| `recommendations.csv` | match |
| `row_counts.csv` | match |
| `seed_centroid.csv` | match |
| `summary_metrics.csv` | match |
| `code/02_build_playlist.py` (preserved copy) | match |

Expected difference, not a mismatch:

- `ratings_template.csv`, both runs. Same 10 `track_id` values in the same order. The preserved file has all 10 fit and keep cells filled; the regenerated file is an empty template, because the scripts create the template and do not carry the author's ratings.

Not comparable:

- `data/derived/checkpoint3_workflow/*.csv` and `data/derived/checkpoint3_autonomous_eligible_pool.csv`. The repository keeps only `data/derived/.gitkeep`, so no preserved file exists to compare. The files were regenerated and are listed for completeness, not scored as matches.

### 4.2 Integrity of the original

- 74 files were present when the manifest was taken: the whole project excluding `.venv` and `.git`.
- 42 of those 74 are the run folders (`results/workflow/`, 22 files), the autonomous run folder (`results/autonomous/`, 16 files), the raw CSV (`data/raw/spotify_tracks.csv`), and the logs (`logs/`, 3 files: `.gitkeep` and the two model-call logs).
- Those 42 were rechecked against the manifest after both runs: **0 changed, 0 missing**. They were checked again on 2026-12-02: still 0 changed. This is the evidence that no write escaped the two copies.
- The other 32 of the 74 are documentation, configuration, and earlier results (`src/`, `results/00_*`, `results/01_*`, `results/checkpoint3_*`, `AGENTS.md`, `README.md`, `plan.md`, `mistakes.md`, `requirements.md`, `pyproject.toml`, `uv.lock`, and similar). They were unchanged at the moment the reproduction finished.
- Six of those files were edited **after** reproduction, deliberately, as documentation updates: `README.md`, `requirements.md`, `mistakes.md`, `results/final_analysis.md`, `results/verification_record.md`, and `results/checkpoint4_verification_worksheet.csv` (the last by the author, when the worksheet was completed). One file was created after reproduction: `results/checkpoint4_reproduction_hashes.csv`. None of these is a run output and none is part of the 42.

So "74 files, 0 changed" describes the whole project at the end of the runs; "42 files, 0 changed" describes the run outputs, raw data, and logs, which are the files reproduction must not alter and which remain unaltered now. The 32-file difference is documentation and config, partly edited afterwards on purpose. The two counts are not in conflict and should not be read as two different integrity results for the same set.

### 4.3 Comparison summary

- 19 computational outputs matched.
- 1 preserved code copy matched (the autonomous script copies itself into its run folder).
- 2 rating templates differed as expected, because the scripts write an empty template and the preserved copies hold the author's ratings.
- 4 derived files had no preserved comparison, because the repository keeps only `data/derived/.gitkeep`.
- 0 unexplained mismatches.

Limit: this shows that the saved code regenerates the saved computational outputs from the raw file under the same interpreter and package versions. It does not test whether the method was a good choice. It is separate from the fresh-session repeat, which tests consistency and is reported in `results/repeat_report.md`.

Status: **complete; 19 computational outputs and one code copy matched, two rating templates differed as expected, four derived files had no preserved comparison, zero unexplained mismatches.** Per-file hashes are in `results/checkpoint4_reproduction_hashes.csv`. Execution: agent. Author review: reviewed 2026-12-02.

## 5. Sign-off

| Item | Checked by | Date | Result |
|---|---|---|---|
| Independent mean fit, both conditions | author | 2026-12-02 | 4.4 and 3.5; marked pass in the worksheet |
| Independent keep rate, both conditions | author | 2026-12-02 | 0.8 and 0.4; marked pass in the worksheet |
| Independent subset means | author | 2026-12-02 | 4.4 / 4.4 / 2.6; marked pass in the worksheet |
| Code reproduction | agent (executed); author (reviewed) | 2026-12-02 | 19 computational outputs and 1 code copy matched |
| Reproduction differences explained | agent (executed); author (reviewed) | 2026-12-02 | rating templates differ by design; derived files not preserved |

The author's independent checks are complete and marked pass in `results/checkpoint4_verification_worksheet.csv`; they are the author's own work and are recorded separately from the reproduction. The reproduction was executed by the agent and reviewed by the author on 2026-12-02. No other check is marked complete on the strength of the reproduction.
