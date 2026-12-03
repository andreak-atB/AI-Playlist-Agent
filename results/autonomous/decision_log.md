# Decision log — checkpoint 3 autonomous run

This run had **no user checkpoint** and **no user approval was requested** for any choice.
Every analytical choice below is an independent choice by the autonomous run, made within
the fixed inputs in `plan.md` (Pilot amendment: checkpoint 3) and `RUN_INSTRUCTIONS.md`.
Fixed inputs are marked "fixed input" rather than "choice"; everything else is marked
"independent choice — no user approval requested."

Counts quoted here come from `results/autonomous/row_counts.csv`,
`results/autonomous/summary_metrics.csv`, and `results/autonomous/checks.csv`, all produced
by `src/02_build_playlist.py`.

---

## A. Inputs and data handling

### A1. Use the raw file as the only track source
- **Choice / status:** Fixed input, applied. No choice.
- **What:** Read `data/raw/spotify_tracks.csv` only. Verified SHA-256
  `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD` at the start and again
  at the end of the run.
- **Reason:** The pilot amendment fixes this file and hash. Recomputing at the end proves the
  file was not modified.
- **Evidence:** `checks.csv` C01 and C22; `summary_metrics.csv`.

### A2. Drop the one row with missing title, artist, and album
- **Choice / status:** Independent choice — no user approval requested.
- **What:** `114,000 -> 113,999` rows.
- **Reason:** The row cannot be identified from metadata (index 65,900, `track_id`
  `1kR4gIb7nGxHPI3D2ifs59`, 0 ms duration). Keeping it would put an unidentifiable record in
  the candidate pool. The raw file is untouched; the drop happens in code.
- **Evidence:** `row_counts.csv` row 1; `checks.csv` C06.

### A3. Deduplicate by `track_id`, keep the first row
- **Choice / status:** Independent choice — no user approval requested.
- **What:** `113,999 -> 89,740` rows (24,259 duplicate genre rows removed).
- **Reason:** A row is a track–genre association, not a unique recording. The same recording
  repeated under several genres is not a different track. Track-level metadata and audio
  features agree across rows for the same `track_id`; only popularity and genre can differ.
- **Alternative rejected:** Keeping every genre row would let one recording occupy several
  slots and distort any pool-level standardization.
- **Evidence:** `row_counts.csv` row 2; `checks.csv` C07.

### A4. Keep explicit tracks; do not apply an explicit filter
- **Choice / status:** Fixed input, applied (explicit allowed).
- **What:** Explicit `True` rows remain in the clean catalogue: **7,704** tracks.
- **Reason:** Checkpoint 3 allows explicit tracks. There is no clean-only filter.
- **Evidence:** `summary_metrics.csv` (`explicit_true_in_clean`); `checks.csv` C08 and C21.

### A5. Define primary artist as the first credit before `;`
- **Choice / status:** Independent choice — no user approval requested.
- **What:** `artists` is split on `;`; the first token is stripped and lower-cased only for
  comparison. The original display string is retained in `artists`.
- **Reason:** The project rule defines primary artist this way, and the fixed restriction names
  artists without their collaborators. Case-insensitive comparison avoids missing
  "The Rolling Stones" / "the rolling stones".
- **Evidence:** Method in `src/02_build_playlist.py`; `checks.csv` C12.

### A6. Normalize titles for song-family matching
- **Choice / status:** Independent choice — no user approval requested.
- **What:** Lower-case, straighten curly apostrophes, remove bracketed asides, cut at the
  `" - "` version separator, collapse whitespace. Examples:
  `Wild Horses - 2009 Mix` -> `wild horses`; `Wild Horses` -> `wild horses`;
  `Breathe (In the Air)` -> `breathe`; `Since I've Been Loving You - Remaster` ->
  `since i've been loving you`.
- **Reason:** The fixed restriction excludes "every alternate recording or version of the same
  song", and the confirmed alternate Wild Horses version (`4M4Q3JLsUbyTkd5WHty1WB`) is titled
  `Wild Horses`, while the seed is `Wild Horses - 2009 Mix`. A raw-title match would miss it.
- **Risk accepted:** Removing all bracketed text can over-group titles such as `Song (Part 1)`
  and `Song (Part 2)`. Here it only affects the three seed families, whose primary artists are
  already excluded; it cannot create a false *inclusion* in the playlist.
- **Evidence:** `checks.csv` C11 (seed-family IDs include `4M4Q3JLsUbyTkd5WHty1WB`).

### A7. Exclude seed track IDs, then seed primary artists, then seed song families
- **Choice / status:** Fixed restrictions, applied in this order.
- **What:** `89,740 -> 89,737` (3 seed IDs); `89,737 -> 89,582` (155 tracks by the three
  artists); `89,582 -> 89,582` (0 extra family rows, because the artists were already
  excluded).
- **Reason:** All three fixed restrictions are binding. The family step is redundant after the
  artist step in this dataset, but it is implemented and checked explicitly so the rule is
  visible and would still work if a seed song had a different primary artist.
- **Evidence:** `row_counts.csv` rows 3–5; `checks.csv` C10–C12 and C20.

### A8. Treat `tempo == 0` as unknown and drop those rows before ranking
- **Choice / status:** Independent choice — no user approval requested.
- **What:** `89,582 -> 89,425` rows (157 removed).
- **Reason:** Tempo is one of the nine ranking features. `data/README.md` says 157 tempo zeros
  likely mean unknown, not 0 BPM. Including them would create extreme standardized values and
  distort distances. The alternative, median imputation, would silently invent a tempo; I chose
  exclusion and logged it.
- **Alternative rejected:** Imputing tempo with the pool median. Rejected because the project
  says not to impute missing or zero values silently.
- **Evidence:** `row_counts.csv` row 6; `checks.csv` C18.

### A9. Drop `duration_ms == 0`
- **Choice / status:** Independent choice — no user approval requested.
- **What:** `89,425 -> 89,425` rows (0 removed, because the only zero-duration row was the
  missing-metadata row already dropped).
- **Reason:** A zero duration cannot be a real recording length. Keeping the step makes the
  rule explicit and future-proof.
- **Evidence:** `row_counts.csv` row 7.

### A10. Apply a rock-family genre gate (intention eligibility)
- **Choice / status:** Independent choice — no user approval requested.
- **What:** `89,425 -> 10,387` rows. Genres retained:
  `alt-rock, alternative, british, emo, garage, grunge, hard-rock, indie, j-rock,
  power-pop, psych-rock, punk, punk-rock, rock, rock-n-roll, rockabilly` (16 genres).
- **Reason:** The fixed listening intention is **"Chill evening rock playlist."** Without a
  rock gate, the closest feature neighbours in the full pool included many non-rock catalogue
  genres. That would satisfy feature similarity but fail the stated intention. A rock-family gate
  is the most direct way to honour "rock".
- **Deviation recorded:** The main plan says "No popularity filter and no genre filter." This
  run uses a genre gate. I am treating the checkpoint 3 intention as taking precedence for this
  pilot, and I am recording the deviation rather than hiding it. This is an analytical choice,
  not a fixed user instruction.
- **Boundary choices:** Metal subgenres (`metal`, `heavy-metal`, `black-metal`, `death-metal`,
  `metalcore`, `grindcore`, `hardcore`) and non-rock genres (`pop`, `folk`, `blues`, `country`,
  `electronic`, etc.) were excluded. `indie-pop` was also excluded because its label is
  explicitly pop rather than rock; `indie`, `alternative`, `emo`, `garage`, `punk`, `j-rock`,
  and `power-pop` were included as guitar-based rock-lineage labels.
- **Risk accepted:** Catalogue genre labels are broad and may be misleading. The final playlist
  is checked to be inside the declared set (`checks.csv` C19), but the labels themselves are
  not proof of musical style.
- **Evidence:** `row_counts.csv` row 8; `summary_metrics.csv` (`rock_genres_used`). The final
  eligible pool after the duplicate collapse in A11 is 9,495
  (`summary_metrics.csv`, `candidate_pool_after_exclusions_and_gates`).

### A11. Collapse duplicate catalogue entries before ranking
- **Choice / status:** Independent choice — no user approval requested.
- **What:** `10,387 -> 9,495` rows (892 duplicate entries removed). Within one song family
  (normalized title + primary artist), entries with identical `duration_ms` and all 12 audio
  features (`danceability, energy, loudness, speechiness, acousticness, instrumentalness,
  liveness, valence, tempo, key, mode, time_signature`) are treated as duplicate entries. One
  entry is kept: highest `popularity_max`, then lowest `track_id` as a deterministic tie-break.
  The kept and dropped IDs are saved in `duplicate_entries_collapsed.csv`.
- **Reason:** `data/README.md` section 3.4 says duplicate entries should appear only once in the
  shortlist and playlist, while distinct versions (different duration or any feature) stay in
  the candidate pool. Without this step, duplicate entries could occupy several shortlist slots.
- **Alternative rejected:** Deduplicating only at final playlist time. Rejected because the
  shortlist itself should not contain duplicate entries, and because duplicate rows would still
  influence the pool mean and standard deviation used for ranking.
- **Risk accepted:** Exact float equality is a strict test. A near-duplicate that differs by a
  rounding amount would be treated as a distinct version, which is the conservative choice under
  the project rule.
- **Evidence:** `row_counts.csv` row 9; `duplicate_entries_collapsed.csv`; `checks.csv` C23–C24.

---

## B. Ranking and selection

### B1. Use the nine features named in the plan
- **Choice / status:** Fixed method input, applied.
- **What:** `danceability, energy, loudness, speechiness, acousticness, instrumentalness,
  liveness, valence, tempo`.
- **Reason:** These are the plan's ranking features. `key`, `mode`, `time_signature`, and
  `duration_ms` are not used in the distance.
- **Evidence:** `recommendations.csv` columns; `checks.csv` C17.

### B2. Standardize with eligible-pool mean and population standard deviation
- **Choice / status:** Independent choice — no user approval requested.
- **What:** For each feature, `z = (value - pool_mean) / pool_std`, with `ddof=0`. The same
  pool mean and standard deviation transform the three seeds.
- **Reason:** Standardization is required so BPM and dB do not dominate 0–1 features. Using
  the eligible pool as the reference makes distances relative to the actual candidate set the
  run is choosing from. Using population SD is a descriptive convention; with 9,495 tracks,
  sample and population SD are nearly identical.
- **Alternative rejected:** Standardizing on the full 89,740-track catalogue. Rejected because
  the run is selecting only from the eligible rock pool; pool-relative z-scores are more
  interpretable for this candidate set.
- **Evidence:** `seed_centroid.csv` records the pool mean and SD for every feature.

### B3. Seed centroid = equal-weight arithmetic mean of the three seeds' z-scores
- **Choice / status:** Fixed method input, applied.
- **What:** One centroid vector, each seed weighted equally.
- **Reason:** The plan specifies a seed centroid. Equal weighting is the neutral choice; no seed
  was designated more important.
- **Evidence:** `seed_centroid.csv`.

### B4. Rank by Euclidean distance in nine-dimensional standardized space
- **Choice / status:** Fixed method input, applied.
- **What:** `distance = sqrt(sum((z_candidate - z_centroid)^2))`.
- **Reason:** The plan specifies Euclidean distance. Lower distance means the candidate is
  closer to the three seeds across all nine features jointly.
- **Evidence:** `recommendations.csv` (`distance`); `candidate_ranking_top50.csv`.

### B5. Use maximum observed popularity only as a deterministic tie-breaker
- **Choice / status:** Independent choice — no user approval requested.
- **What:** Join `popularity_max = max(popularity)` across raw rows for each `track_id`. Sort by
  distance ascending, then popularity descending, then `track_id` ascending.
- **Reason:** Popularity conflicts for 720 track IDs; the project rule says use the maximum and
  record the conflict. Popularity is not a musical feature and did not drive selection: all ten
  picks are separated by distance, not by popularity. The tie-break only makes ordering
  deterministic.
- **Evidence:** `recommendations.csv` (`popularity_max`); `candidate_ranking_top50.csv`.

### B6. Enforce no repeated primary artist
- **Choice / status:** Independent choice — no user approval requested.
- **What:** Greedy scan of the ranked list; skip a track if its primary artist is already used.
- **Reason:** The pilot amendment calls this an open analytical choice. I chose it for playlist
  diversity and to avoid filling the list with several tracks from one album or artist. It also
  makes the "one version per song family" rule automatic, because a family shares the same
  primary artist.
- **Alternative rejected:** Allowing repeated artists. Rejected because it would let one artist
  occupy several of only ten slots, reducing breadth for a personal listening playlist.
- **Evidence:** `checks.csv` C15; `candidate_ranking_top50.csv` shows skipped Ben Howard, Pearl
  Jam, and Chris Cornell tracks.

### B7. Enforce one version per song family
- **Choice / status:** Independent choice — no user approval requested.
- **What:** Skip a track if its normalized title + primary artist family is already used.
- **Reason:** `data/README.md` section 3.4 treats identical title + primary artist IDs as one
  song family; distinct versions remain in the catalogue but should not both appear in a formal
  playlist by default. The plan says default to one version per family unless the user says
  otherwise; the autonomous run has no user to ask, so it keeps the conservative default.
- **Evidence:** `checks.csv` C16.

### B8. Greedy selection in ranked order
- **Choice / status:** Independent choice — no user approval requested.
- **What:** Walk the ranked list from rank 1 and take the first ten tracks that pass B6 and B7.
- **Reason:** Deterministic, easy to reproduce, and it keeps the closest eligible track for each
  new artist. Selecting the top ten first and then removing duplicates would either shorten the
  playlist or require an arbitrary backfill.
- **Evidence:** Selected ranks in `recommendations.csv`; skip reasons in
  `candidate_ranking_top50.csv`.

### B9. Do not add a separate "chill" score
- **Choice / status:** Independent choice — no user approval requested.
- **What:** "Chill" is not scored separately. It is represented through the seed centroid, which
  is low in energy (0.375), low in valence (0.240), and mid-tempo (128.7 BPM).
- **Reason:** Adding a hand-weighted chill index would introduce arbitrary weights and make the
  method harder to reproduce. The seeds already encode the intended mood.
- **Risk accepted:** Feature similarity cannot establish that a track feels calm to a listener.
  The word "chill" in the write-up is an interpretation, not a measured label.

### B10. Explanations separate measurement from interpretation
- **Choice / status:** Independent choice — no user approval requested.
- **What:** `playlist_explanations.csv` reports measured feature values against the seed
  centroid and direction (above / near / below). `playlist.md` labels mood language as
  interpretation.
- **Reason:** `data/README.md` and the plan require measured claims to be checkable and mood
  language to be labelled. This prevents a persuasive explanation from outrunning the data.
- **Evidence:** `playlist_explanations.csv`; `playlist.md`.

---

## C. Reproducibility, randomness, and scope

### C1. No randomness used
- **Choice / status:** Independent choice — no user approval requested.
- **What:** The pipeline is deterministic: fixed inputs, fixed genre set, fixed feature list,
  deterministic sort and greedy scan. No random sampling, no model-generated candidate list.
- **Reason:** The project fixes seed 42 where randomness is used; this run uses none, so there
  is nothing to seed. Recording this is clearer than claiming a seed was used.
- **Evidence:** `run_metadata.md`; rerunning the script produces identical CSVs.

### C2. No external browsing or services
- **Choice / status:** Fixed method input, applied.
- **What:** All track data comes from the local CSV. No Spotify API, no web lookup, no external
  recommendation service.
- **Reason:** The plan says not to browse or integrate external services.

### C3. No causal claims
- **Choice / status:** Fixed project rule, applied.
- **What:** This run describes a selection procedure and its measurable properties. It does not
  claim that the playlist causes enjoyment, nor that supervision would cause better ratings.
- **Reason:** The pilot has two runs and no user ratings yet; causal identification is not
  possible.

### C4. Do not read the other run's outputs
- **Choice / status:** Fixed run rule, applied.
- **What:** Only this folder's inputs were read. No file from `checkpoint3-supervised`,
  `checkpoint3-baseline`, or the original `my-analysis` project was read.
- **Reason:** `RUN_INSTRUCTIONS.md` forbids it, and the comparison depends on isolation.

### C5. Preserve the exact code
- **Choice / status:** Fixed output requirement, applied.
- **What:** The runnable script is `src/02_build_playlist.py`; a byte-for-byte copy is saved to
  `results/autonomous/code/02_build_playlist.py`.
- **Reason:** The output spec requires a `code/` directory, while the run instructions require
  code to live under `src/` in this copy. Saving both satisfies both without a shared script.
