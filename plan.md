# Plan

## Question

How useful and reliable is an AI agent at recommending additional songs from a dataset, given five seed songs and my feedback?

This is a personal case study. The ratings describe usefulness to me, not performance for listeners in general.

## Theory

An agent that ranks candidates primarily by audio-feature similarity to five seed songs — with popularity used only as a minor tie-breaker — will produce playlists that fit the seeds and my stated intention. Structured feedback should improve revised playlists relative to initial ones. Supervised checkpoints should improve constraint adherence and fit relative to an autonomous run, with some possible cost in novelty.

Popularity is not expected to be a strong signal: in this dataset it is only weakly associated with the audio features, and 720 track IDs have conflicting popularity values across repeated genre rows. It can break near-ties, but it should not drive selection.

## Result that would prove me wrong

On the held-out seed sets, the theory is falsified if any of the following holds:

- Mean suitability is at or below 3.0 out of 5, or the keep rate is at or below 50%.
- Revised playlists show no positive paired change from initial playlists.
- Supervised playlists are no better than autonomous playlists, or are worse.
- Any playlist fails basic correctness or instruction-following checks: a track missing from the dataset, an unintended duplicate entry, a repeated seed, the wrong track count, a repeated primary artist, or an explicit track.
- Fewer than 80% of audited explanation claims are correct.
- Recommendations are explained mainly by popularity or genre rather than seed-relative features.
- The headline keep percentage cannot be reproduced by counting the saved ratings, or the run cannot be reproduced from its saved inputs and settings.

I will report descriptive paired differences, not causal claims.

## Design

- Four seed sets: two development sets for iteration and two held-out sets for final evaluation.
- Five seed songs per set, from different primary artists.
- Ten recommendations per playlist.
- Four conditions per set: autonomous initial, autonomous revised, supervised initial, supervised revised.
- Sixteen playlists and 160 track ratings in total.
- Supervised mode uses three checkpoints: candidate pool, 15-track shortlist, final 10 with explanations.
- Autonomous mode completes the same stages without asking for guidance.
- Structured feedback covers fit rating, keep/reject, and free-text direction.
- Presentation uses neutral playlist IDs; the condition mapping is hidden until ratings are complete.
- One fresh-session repeat, run as a consistency check (revised 2026-12-02): a single fresh autonomous session using the same model name, the same three confirmed seeds, the same intention, and the same constraints, with no new ratings.
  - **This replaces the earlier held-out-set proposal (2026-12-02).** The previous line here read: "One fresh-session repeat on a held-out set, using the same seeds, intention, constraints, and rating criteria." That proposal is not being run. The pilot used the three confirmed seeds and no held-out set was ever built, and no new ratings are being collected, so the rating-criteria and held-out-set parts were dropped.
  - **It is not an exact replication of the original context.** The clean copy excludes `AGENTS.md`, `plan.md`, `RUN_INSTRUCTIONS.md`, and the original `instructions.md` file. The task constraints were restated word for word in `TASK.md`, but the surrounding instruction context differs. The model is requested by name only; the underlying version behind the free endpoint cannot be verified, so a difference cannot be attributed to the fresh session alone.
  - **Compared on three things only:** track overlap with the two earlier playlists, method choices, and restriction compliance. It is not a test of recommendation quality and it supports no causal claim.
- An alternative-model repeat is optional.

## Rating criteria

- Fit: 1 = wrong mood or context; 2 = weak; 3 = neutral or plausible; 4 = good; 5 = strong fit.
- Keep: yes or no.
- Notes: free text, including reasons such as "too energetic" or "not acoustic enough."
- Each seed set gets a written intention before generation.

## Recommendation method

- Look up seed recordings by title, artist, and track ID. Show all plausible matches and ask the user to resolve ambiguity. If a song is absent, say so; never substitute silently.
- Build a clean candidate catalogue:
  - Drop the row missing title, artist, and album: 114,000 -> 113,999.
  - Deduplicate by track_id: 113,999 -> 89,740.
  - Keep explicit == False: 89,740 -> 82,036.
  - Group title + primary artist for selection: 82,036 tracks -> 74,088 title + primary-artist groups. Distinct versions remain separate recordings within a group; 74,088 is a grouping count, not a final playlist count.
- Rank candidates by Euclidean distance to the seed centroid across nine standardized features: danceability, energy, loudness, speechiness, acousticness, instrumentalness, liveness, valence, and tempo.
- No popularity filter and no genre filter.
- Popularity is a minor tie-breaker only when feature distances are close. When the same `track_id` has conflicting popularity values, use the maximum observed value and record the conflict.
- Diversity: no repeated primary artist; at most two tracks per genre.
- Explanations compare measured feature values to the seed centroid. Mood language is labelled as interpretation.
- Validate every track and every measured claim before presenting a playlist.
- Do not browse or integrate external services.

**Duplicate and version rule:**

- Same `track_id` = same recording. Multiple genre rows for one ID are not different tracks.
- Different `track_id`, same normalized title + primary artist, and identical duration + all audio features = **duplicate entry**. Include only one in the shortlist and playlist, and record which `track_id` was used.
- Different `track_id`, same normalized title + primary artist, but different duration or any audio feature = **distinct version**. Keep it in the candidate pool and shortlist; do not discard it as a duplicate.
- For the formal playlists, ask the user whether both versions should be eligible in one playlist; default to one version per title + primary artist unless the user says otherwise. Record the decision.
- Album name alone does not decide whether two IDs are the same recording.

Because the playlist forbids repeated primary artists, two versions by the same primary artist cannot both appear unless that constraint is explicitly relaxed.

## Measures

Usefulness, judged by me:

- Mean fit rating.
- Percentage of recommendations kept.
- Initial vs revised change, paired by seed set.
- Supervised vs autonomous comparison.

Reliability, checked against evidence:

- Every track exists in the dataset.
- Seed recordings are matched correctly.
- Track count, unintended duplication, seed-exclusion, clean-only, and artist restrictions are met.
- Explanation claims agree with feature values.
- Run inputs, prompts, settings, script names, and outputs are saved and reproducible.
- The headline keep percentage can be independently counted from the ratings.

## What would count as disappointing performance

- Mean fit at or below 3.0, or keep rate at or below 50%.
- No improvement after feedback.
- No advantage from supervision, or worse performance.
- Any basic correctness or instruction-following failure.
- Explanation accuracy below 80%.
- A headline number that cannot be reproduced from the saved ratings.

## Analysis choices

- `track_id` identifies a catalogue recording; normalized title + primary artist identifies a song family for duplicate checks. Across different IDs in a family, identical duration + all audio features = duplicate entry; different duration or features = distinct version.
- Primary artist is the first name before `;`, compared case-insensitively.
- Popularity is descriptive and a minor tie-breaker, never a primary ranking feature.
- The one row missing metadata is excluded from the candidate pool; it is kept in the raw file.
- Zeros in tempo and time_signature are treated as unknown values, not true zeros.
- Fixed random seed: 42, where randomness is used.
- Model calls and agent turns are logged to `logs/model_calls.jsonl` with prompt, output, model name, timestamp, and purpose.
- Numbers used in write-ups are saved under `results/`.
- Failed or invalid outputs are preserved before any retry.

## Pilot amendment: checkpoint 3

**Status:** Approved by the author 2026-11-27. This section is additive. It does not replace the main design above, and it does not claim that the larger four-set, four-condition study has been completed. The larger design remains a possible later extension.

**Precedence:** For checkpoint 3 only, this amendment takes precedence over any conflicting requirement in the main design above, in `AGENTS.md`, or in any other project instruction. Where the two disagree — for example five seeds versus three, four conditions versus two, clean-only recommendations versus explicit tracks allowed, or a fixed no-repeated-primary-artist rule versus an open analytical choice — the checkpoint 3 rule in this section applies. Outside checkpoint 3, the main design still applies.

### Purpose and scope

- Run the same playlist task once under supervision and once autonomously.
- Three confirmed seed songs, one shared listening intention, ten recommendations per run.
- One supervised run and one autonomous run. No initial-plus-revised comparison in this pilot.
- The comparison is descriptive: two runs and 20 track ratings. It cannot isolate a causal effect of supervision. No causal claims.

### Fixed inputs for both runs

| Input | Value |
|---|---|
| Starting dataset | `data/raw/spotify_tracks.csv`, SHA-256 `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD` |
| Seed 1 | Pink Floyd — “Breathe (In the Air)”, `2ctvdKmETyOzPb2GiJJT53` |
| Seed 2 | The Rolling Stones — “Wild Horses - 2009 Mix”, `52dm9op3rbfAkc1LGXgipW` (version A) |
| Seed 3 | Led Zeppelin — “Since I've Been Loving You - Remaster”, `1SDiiE3v2z89VxC3aVRKHQ` |
| Listening intention | “Chill evening rock playlist.” |
| Seed confirmation | `results/checkpoint3_seed_confirmation.csv` |
| Recommendations per run | 10 |

Exactly these three `track_id`s are the seeds. No substitution, and no other recording of these songs counts as a seed.

### Fixed restrictions for both runs

| Restriction | Status for checkpoint 3 |
|---|---|
| Explicit tracks | **Allowed.** The user chose clean-only = no. |
| Seed artists in recommendations | **Not allowed.** Exclude any recommendation whose primary artist is Pink Floyd, The Rolling Stones, or Led Zeppelin. Primary artist is the first name before `;`, compared case-insensitively. |
| Seed songs in recommendations | **Not allowed.** Exclude the three seed `track_id`s and every alternate recording or version of the same song. “Same song” means the same normalized title + primary artist family, so the alternate Wild Horses version (`4M4Q3JLsUbyTkd5WHty1WB`) is excluded along with `52dm9op3rbfAkc1LGXgipW`. |
| Three seeds | Fixed task requirement. |
| Ten recommendations | Fixed task requirement. |
| Seeds from different primary artists | Not required. The earlier assumption is removed. |
| Genre quota (e.g. max two per genre) | Not imposed. The user did not choose one. |
| No repeated primary artist | **Open analytical choice**, not a fixed user restriction. The supervised run may propose it; the autonomous run may decide independently. |

### Method and data treatment

- Analytical choices are not frozen in advance merely to make the runs identical.
- The supervised run first proposes its recommendation method and material data-treatment decisions to the user. The user approves or revises them before recommendations are generated. The decision log records what was approved.
- The autonomous run receives the same task constraints and output requirements, but no method proposal and no user feedback. It makes and documents its own choices independently.
- The two runs may therefore differ in method and data treatment. That difference is part of the descriptive comparison, not a controlled causal treatment.

### Outputs per run

Each run preserves, under its own path:

- `recommendations.csv` — rank, `track_id`, title, artists, and the feature values used.
- `method.md` — plain-English description of the actual method.
- `checks.csv` — verification of dataset membership, seed exclusion (including alternate versions), duplicate checks, and the fixed restrictions above.
- `decision_log.md` — choices, reasons, and whether the user approved them; autonomous choices marked as independent.
- `run_metadata.md` — available model/settings information, commands, and reproduction steps.
- `instructions.md` — the task instructions given to the run.
- `code/` — the actual code used.
- `ratings_template.csv` — empty; the agent never fills in ratings.

The rating template columns are `track_order`, `track_id`, `track_name`, `artists`, `fit_1_5`, `keep_yes_no`, and `comments`; the rating cells stay blank.

The supervised run writes to `results/workflow/`; the autonomous run writes to `results/autonomous/`. Each run has its own code, logs, and derived data. No shared recommendation scripts are built before the runs; shared setup is limited to input documentation, the baseline copies, and empty output folders.

### Evaluation

- The user rates each track for fit (1–5), keep (yes/no), and short comments.
- The rating templates are created empty. The user fills them.
- Where practical, ratings are recorded before persuasive song-selection explanations are shown. Full blinding is not claimed because the user has seen parts of the supervised process.
- The pilot reports descriptive differences in mean fit and keep rate, plus verification results. It does not test the main plan's falsification criteria.

### Preservation

- The existing `data/README.md`, `AGENTS.md`, `results/00_*`, `results/01_*`, and the main design above remain unchanged in substance.
- Each run's code and outputs are preserved in the final repository under distinct paths so neither overwrites the other.

## Status

- Plan agreed and saved in the project root.
- Duplicate/version rule refined: different IDs with identical title + primary artist + duration + audio features = duplicate entry; different IDs with differing duration or features = distinct version.
- First data report completed and saved at `results/00_first_data_report.md`.
- Checkpoint 3 pilot amendment approved by the author on 2026-11-27 and saved above. For checkpoint 3 it takes precedence over conflicting parts of the main design.
- Three seed recordings confirmed and saved in `results/checkpoint3_seed_confirmation.csv`; Wild Horses version A (`52dm9op3rbfAkc1LGXgipW`) is the seed.
- Checkpoint 3 pilot completed on 2026-12-01. Both runs were delivered, verified against the raw file, and rated.
- Supervised run preserved at `results/workflow/`; autonomous run preserved at `results/autonomous/`; comparison in `results/final_analysis.md`.
- Pilot result, descriptive only: supervised mean fit 4.4 with 8 of 10 kept; autonomous mean fit 3.5 with 4 of 10 kept. The five shared tracks were rated identically; the difference sits in the five tracks unique to each run.
- The main four-set design has not been started. It remains a possible later extension.
- Repeat design revised on 2026-12-02: one fresh autonomous session, same model name, same three seeds, intention, and constraints, no new ratings, compared on track overlap, method choices, and restriction compliance. A clean copy was prepared at `../repeat-2026-12-02`, and the repeat ran there on 2026-12-02.
- Repeat completed on 2026-12-02. Its outputs are imported unchanged into `results/repeat/`, and the comparison is in `results/repeat_report.md`. It shared 3 of 10 tracks with the autonomous run and 1 of 10 with the supervised run; all 29 of its restriction checks passed. No new ratings were collected.
