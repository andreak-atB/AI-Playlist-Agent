# Final analysis: supervised versus autonomous playlist recommendation

**Date:** 2026-12-01
**Scope:** Two runs of the same 10-track playlist task, one supervised and one autonomous. The formal four-set design was not run.
**Status:** Analysis complete. Independent verification of the headline numbers is complete (19 of 19 author checks matched and marked pass). Code reproduction was executed by the agent in two disposable copies and all 19 computational outputs plus one code copy matched; the author reviewed that evidence on 2026-12-02. See `results/verification_record.md`.
**Sources:** `results/workflow/` (supervised), `results/autonomous/` (autonomous), `results/checkpoint3_summary.csv`, `results/checkpoint3_ratings_combined.csv`, `src/02_checkpoint3_comparison.py`.

## 1. What was run

Both runs received the same fixed inputs:

- Three seed recordings: Pink Floyd — “Breathe (In the Air)” (`2ctvdKmETyOzPb2GiJJT53`), The Rolling Stones — “Wild Horses - 2009 Mix” (`52dm9op3rbfAkc1LGXgipW`), Led Zeppelin — “Since I've Been Loving You - Remaster” (`1SDiiE3v2z89VxC3aVRKHQ`).
- Intention: “Chill evening rock playlist.”
- Explicit tracks allowed.
- No recommendation whose primary artist is Pink Floyd, The Rolling Stones, or Led Zeppelin.
- No seed song and no alternate version of a seed song.
- Ten recommendations.

The supervised run proposed its method and shortlist for approval. The autonomous run made the same class of choices without a user checkpoint. Each run worked in its own project copy from the same baseline and wrote only to its own results folder.

## 2. How the runs differed

| | Supervised | Autonomous |
|---|---|---|
| Eligible pool | 6,359 tracks | 9,495 tracks |
| Genre gate | 9 core-rock labels | 16 rock-family labels |
| Labels added by the wider gate | — | `alternative`, `british`, `emo`, `garage`, `indie`, `j-rock`, `power-pop` |
| Duration gate | 45 s to 10 min | only `duration_ms == 0` dropped |
| Duplicate handling | 820 IDs collapsed | 892 entries collapsed |
| Explicit tracks | allowed (301 in pool) | allowed (7,704 in cleaned data) |
| Distance | root-mean-square of z-differences | Euclidean sum of z-differences |
| Same-title cover of a seed song | excluded after decision D9 (user-confirmed) | not required under the written definition; left eligible, ranked outside the top 50 |
| Supervision | method and 15-track shortlist approved | none |

The distance columns in the two `recommendations.csv` files are on different scales. They must not be compared across runs.

## 3. Verification

| Check | Supervised | Autonomous |
|---|---|---|
| Run's own checks | 154 rows, 154 passed | 24 rows, 24 passed |
| Explanation claims rechecked | 220 rows, 220 passed | not applicable |
| Supervisor re-match against raw CSV | 10 rows, 0 mismatches | 10 rows, 0 mismatches |
| Seed IDs / seed artists / alternate version in playlist | 0 / 0 / 0 | 0 / 0 / 0 |
| Distinct track IDs / primary artists | 10 / 10 | 10 / 10 |
| Raw SHA-256 before and after | `B202FA…177BD` | `B202FA…177BD` |

The supervisor also rebuilt the autonomous eligible pool from the raw file and got 10,387 rows before duplicate collapse, matching the run's `row_counts.csv`. Distances in both runs were recomputed from raw values; the maximum difference was below 5 × 10⁻⁷.

**Correction:** an earlier comparison note in this session said the supervised pool excluded explicit tracks. It did not; the pool contains 301 explicit tracks. Both runs allowed explicit tracks and neither playlist contains one. Logged in `mistakes.md`.

## 4. Ratings

Ratings are the user's: fit 1–5, keep yes/no, short comments. The agent did not fill or adjust them. These are one listener's ratings of the two ten-track playlists: a subjective single-listener benchmark whose results cannot be generalised beyond this listener and task.

| Condition | Tracks | Mean fit | SD fit | Kept | Keep rate |
|---|---:|---:|---:|---:|---:|
| Supervised | 10 | 4.40 | 0.52 | 8 | 80% |
| Autonomous | 10 | 3.50 | 1.08 | 4 | 40% |

Split by whether a track appears in both playlists:

| Condition | Subset | Tracks | Mean fit | Kept |
|---|---|---:|---:|---:|
| Supervised | Shared | 5 | 4.40 | 4 / 5 |
| Supervised | Supervised-only | 5 | 4.40 | 4 / 5 |
| Autonomous | Shared | 5 | 4.40 | 4 / 5 |
| Autonomous | Autonomous-only | 5 | 2.60 | 0 / 5 |

Five tracks were recommended by both runs: Nutshell, Present Tense, Sailing, Exit Music (For A Film), Seasons. Their ratings are identical in both sheets, including the same “no” on Seasons.

Figure: `results/checkpoint3_fit_comparison.png`.

## 5. What the ratings show

- The overall gap is 0.9 fit points and 40 percentage points of keep rate.
- The gap comes entirely from the five tracks that only one run picked. Every autonomous-only pick was rejected; four of the five supervised-only picks were kept.
- Every autonomous-only rejection is a genre or tempo comment: “not rock” four times, “too slow” twice.
- The five shared tracks were rated identically, so the difference is in what each run added beyond the common core, not in how the common core was rated.
- Fit and keep are not redundant: three track-ratings scored 4 but were marked “no” (“too mellow”, “too mellow/country”, “too strong”).

Four of the five autonomous-only picks were rejected as “not rock” and two as “too slow”. The comments are consistent with a mismatch in genre or pace between those tracks and the stated intention. They do not establish that the wider genre gate produced the ratings: the runs also differed in pool size, duration filter, and distance metric, and the five tracks differ by construction. The observation that the wider gate admitted `british` folk and indie tracks whose only rock claim is a catalogue label describes the pool, not a cause.

## 6. Limitations

- **Rating order.** The supervised sheet was completed before the autonomous run existed. The autonomous sheet was completed after the user had seen the supervised playlist and its summary. A contrast or anchoring effect cannot be ruled out.
- **No blinding.** Conditions were obvious from the method and the track lists.
- **One run per condition, ten tracks each.** The differences are descriptive. No confidence interval or significance test is reported, and none should be inferred.
- **Discovery versus fit.** Discovery was the stated goal, but novelty was not systematically measured. Fit and keep are the only rated outcomes; the repeat's overlap is a consistency measure, not a novelty score.
- **Not a causal design.** Supervision, genre gate, pool size, duration gate, and distance metric all changed together. The pilot cannot separate their effects.
- **Genre is a catalogue label.** “Rock” membership here means a label in the dataset, not an audio property.
- **Cover handling differed.** The written definition of a seed “version” was normalized title + primary artist, so a cover by another artist was not required to be excluded. The supervised run raised it as decision D9 and the user chose exclusion; the autonomous run could not see that decision. The cover ranked outside the top 50, so the delivered playlist is unaffected. The weak point is the requirement, not the run.

## 7. What this does not show

- It does not show that supervision causes better playlists.
- It does not test the main plan's thresholds. For context only: the autonomous keep rate (40%) is below the main plan's 50% bar, and the supervised rate (80%) is above it. With one run and ten tracks, that is not a test of the criterion.
- It does not show that the wider genre gate caused the rejections, though the comments point at genre.

## 8. Repeat check (consistency)

A fresh session was given the same seeds, intention, and written constraints in a clean copy without the earlier outputs. It produced a different ten. Overlap, from `results/repeat_overlap_summary.csv`:

| Pair | Shared |
|---|---:|
| supervised vs autonomous | 5 |
| supervised vs repeat | 1 |
| autonomous vs repeat | 3 |
| all three | 1 |

The repeat passed all 29 of its own restriction checks, and a direct recheck against the raw file found no seed, no alternate version, no banned artist, and no missing track. Its method differed in the genre gate, mood guardrails, distance weighting, diversity rule, and the reading of what counts as a seed "version": it excluded a same-title cover that the autonomous run had left eligible, without seeing that decision.

No new ratings were collected, so this is a consistency result: the same wording did not produce the same playlist. The comparison covers overlap, method choices, and restriction compliance only. Missing context files and the possible model-version difference prevent treating the divergence as an effect of fresh-session randomness. It is not a quality comparison and supports no causal claim. Full method comparison and limits are in `results/repeat_report.md`.

## 9. Files

| Path | Contents |
|---|---|
| `results/workflow/` | supervised run, as delivered |
| `results/autonomous/` | autonomous run, as delivered |
| `results/repeat/` | repeat: playlist, code, method, checks, metadata |
| `results/checkpoint3_ratings_combined.csv` | 20 ratings with condition and shared/unique flags |
| `results/checkpoint3_summary.csv` | the summary table above |
| `results/checkpoint3_fit_comparison.png` | figure |
| `results/repeat_comparison.csv` | track membership across all three playlists |
| `results/repeat_overlap_summary.csv` | pairwise overlap counts |
| `results/repeat_report.md` | repeat method comparison, compliance, limits |
| `logs/checkpoint3_supervised.jsonl`, `logs/checkpoint3_autonomous.jsonl`, `logs/repeat_model_calls.jsonl` | model-call logs, unchanged |

Code stays in each run's own folder: `results/workflow/code/` and `results/autonomous/code/`. Both runs used `02_...` script names, so the code was not merged into `src/`.

**Reproduce the comparison:**

```
uv run python src/02_checkpoint3_comparison.py
uv run python src/03_repeat_comparison.py
```

The runs themselves are reproduced by the commands in `results/workflow/run_metadata.md` and `results/autonomous/run_metadata.md`.

## 10. Submission map

| Submission part | Location | Status |
|---|---|---|
| Analysis (50%) | this file | complete; headline numbers independently checked |
| Error analysis (reflection evidence) | `mistakes.md` | complete; includes synthesis |
| One-page reflection (30%) | `reflection.md`, `reflection.pdf` | final, author-approved 2026-12-03 |
| Verification record (20%) | `results/verification_record.md`, `results/checkpoint4_verification_worksheet.csv` | complete; author's 19 checks pass, reproduction agent-executed and author-reviewed |
| Repository guide | `README.md` | complete |
| Requirements reconciliation | `requirements.md` | complete |
| Repeat (session output) | `results/repeat/`, `results/repeat_report.md` | complete; consistency only, no ratings |
| Packaging | GitHub repository and ZIP | repository published; ZIP built from the published commit with the raw CSV excluded; raw-data inclusion pending the professor's response |

Model used for both runs: DeepSeek V4.1 Flash Free (`opencode/deepseek-v4.1-flash-free`), recorded in each run's `run_metadata.md`.

The headline numbers are descriptive: supervised mean fit 4.4 with 8 of 10 kept; autonomous mean fit 3.5 with 4 of 10 kept; the five shared tracks were rated identically.
