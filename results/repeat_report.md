# Repeat check: a fresh session on the same question

**Date:** 2026-12-02
**Purpose:** the brief asks for the same question to be re-run in a fresh session or with another permitted model, and the differences explained. This is that re-run, treated as a **consistency check**, not a test of recommendation quality. No new ratings were collected. The comparison is limited to track overlap, method choices, and restriction compliance.

**Provenance:** a clean copy at `../repeat-2026-12-02` containing the raw dataset, `data/README.md`, the seed confirmation, the data-profiling scripts, and `TASK.md` with the original constraints. Prior recommendations, outputs, ratings, comparisons, and later findings were excluded. Model requested: DeepSeek V4.1 Flash Free (`opencode/deepseek-v4.1-flash-free`). The model identifier is what the harness reported; the underlying version behind the free endpoint cannot be verified.

**Outputs:** copied unchanged into `results/repeat/`; the exact task file is at `results/repeat/TASK.md`; code in `results/repeat/code/`. The model-call log at `logs/repeat_model_calls.jsonl` is **reconstructed after execution**, not a live capture; see `logs/repeat_model_calls_README.md`. The copy's own hashes are recorded in `results/repeat/run_metadata.md`.

## 1. Restriction compliance

The repeat ran 29 validation checks, all passing (`results/repeat/validation_checks.csv`). The supervisor rechecked the essentials directly against `data/raw/spotify_tracks.csv`, without reusing the repeat's code:

| Check | Result |
|---|---|
| 10 rows, 10 distinct `track_id`s | pass |
| 10 distinct primary artists | pass |
| Every track present in the raw file | pass |
| Duration and nine feature values match the raw rows | 0 mismatches |
| No seed ID and no alternate Wild Horses ID (`4M4Q3J…`) | none present |
| No banned primary artist, and none in any artist credit | none |
| No track with a seed song's version-free title | none |
| Explicit tracks allowed; none selected | 0 of 10 |

Restriction compliance is the one part of this check that is pass/fail. It passes.

## 2. Track overlap

From `results/repeat_overlap_summary.csv` and `results/repeat_comparison.csv`:

| Pair | Shared tracks |
|---|---:|
| supervised vs autonomous (the original comparison) | 5 |
| supervised vs repeat | 1 |
| autonomous vs repeat | 3 |
| all three | 1 |

The repeat shares **3 of 10** tracks with the autonomous run and **1 of 10** with the supervised run. Seven of its ten tracks appear in neither earlier playlist. The single track in all three is "Sailing" (Rod Stewart).

Overlap counts only. With no ratings, nothing here says which playlist is better.

## 3. Method choices

| Choice | Original autonomous run | Repeat |
|---|---|---|
| Cleaning | Drop 1 metadata row, dedupe `track_id`, drop `tempo == 0` | Same, plus drop `duration == 0` and `time_signature` 0/1 (1,008 rows) |
| Genre gate | 16 rock-family catalogue genres, including emo, garage, j-rock, power-pop, punk | 10 core genres, or at least two of blues/folk/guitar/rock-n-roll; high-intensity subgenres excluded |
| Mood guardrails | None | Energy ≤ 0.6, loudness ≤ −4.5 dB, speechiness ≤ 0.2, tempo 70–155, duration 2–10 min |
| Seasonal filter | None | Holiday titles removed |
| Distance | Unweighted Euclidean to the seed centroid, z-scored on the pool | Weighted Euclidean, energy 1.6, loudness 1.2, tempo/acousticness 1.0, down to instrumentalness 0.3 |
| Selection | First 10 ranked tracks with a new artist and a new song family | Maximal marginal relevance (λ = 0.25) plus one track per artist |
| Version handling | Collapse only identical-signature duplicate entries (892); distinct versions stay in the pool | Collapse to one version per title + artist before selection (331) |
| Seed "version" rule | Title + primary artist, so a same-title cover by another artist stayed eligible | Version-free title, any artist, so the Flying Burrito Brothers cover of "Wild Horses" is excluded |
| Output schema | `recommendations.csv`; ratings columns `fit_1_5`, `keep_yes_no` | `playlist.csv`; ratings columns `rating`, `notes` |

The cover decision is the sharpest difference. The original autonomous run left the cover eligible because the written rule defined a version as title + primary artist. The repeat, given the same ambiguous wording, read "every alternate recording or version" as covering other artists and excluded it. It reached that reading on its own: the earlier decision log was not in the clean copy.

Selection pool: the repeat finished with 1,744 candidate songs after guardrails and version collapse (`results/repeat/candidate_pool_summary.csv`), against 9,495 tracks in the original run.

## 4. What the differences show

The repeat did not reproduce either earlier playlist. With the same seeds, intention, and written constraints, it built a different candidate pool and a different ten. Those are the only comparisons this check supports: overlap counts, method choices, and restriction compliance.

The method table explains where the divergence enters: a narrower genre gate, added mood guardrails, weighted distance, a diversity penalty, and the broader cover rule. But this design cannot attribute the difference to any one of them, and cannot attribute it to the fresh session either: the model is requested by name only, its underlying version is unknown, and the instruction context differs. That is a limit, not a finding.

For the assignment, the useful result is narrower and still informative: a fresh session with the same task wording produced a materially different answer, while still complying with every fixed restriction. Context files and the possible model version differed, so the difference cannot be attributed to fresh-session randomness. The earlier two-run comparison should therefore be read as describing two particular runs, not as a stable property of the task.

## 5. Limits

- **No ratings.** This says nothing about recommendation quality. Fit and keep judgements are unavailable for the repeat.
- **Model version unknown.** The free endpoint is not a pinned checkpoint.
- **Context differs.** `AGENTS.md`, `plan.md`, `RUN_INSTRUCTIONS.md`, and the original `instructions.md` were excluded. The constraints were restated word for word, but the surrounding context was not identical.
- **One run.** No distribution, no replication.
- **Scratch code removed.** The repeat used temporary exploration scripts and deleted them, as its `run_metadata.md` states. The permanent pipeline is the four scripts in `results/repeat/code/`.
- **Model-call log reconstructed, not captured.** `logs/repeat_model_calls.jsonl` holds four records written in one run of the repeat's `04_write_model_call_log.py` after the session. They draw on `results/repeat/TASK.md`, `decision_log.md`, `run_config.json`, `candidate_pool_summary.csv`, `playlist.csv`, `validation_checks.csv`, and the session's retrospective account. They carry no request IDs or token counts, share one timestamp (the logger's execution time), cannot be ordered, and cannot show that no other calls occurred. They are not verified live model-call records. Sources and limitations: `logs/repeat_model_calls_README.md`.

## 6. Files

| File | Contents |
|---|---|
| `results/repeat/TASK.md` | The exact task file the repeat was given (SHA-256 `9CA362184FF59F37C81645DC2E677D7572BD2C321297CBC007E5528799A92645`) |
| `results/repeat/playlist.csv` | The ten tracks with the features used |
| `results/repeat/decision_log.md` | Every method choice and its reason |
| `results/repeat/run_config.json` | Weights, guardrails, genre sets, parameters |
| `results/repeat/candidate_pool_summary.csv` | Row counts at every filtering step |
| `results/repeat/validation_checks.csv` | 29 checks, all pass |
| `results/repeat/run_metadata.md` | Model identifier, commands, environment, hashes |
| `results/repeat/code/` | The four run scripts, unchanged |
| `logs/repeat_model_calls.jsonl` | Reconstructed model-call log; see the provenance note |
| `logs/repeat_model_calls_README.md` | Sources and limitations of the reconstructed log |
| `results/repeat_comparison.csv` | Every track in any playlist, with membership flags |
| `results/repeat_overlap_summary.csv` | Pairwise overlap counts and shared IDs |
