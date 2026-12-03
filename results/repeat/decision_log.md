# Decision log — autonomous playlist run

**Status: all choices below are independent choices by the agent. No user checkpoint was
requested, and no user approval was given or needed. Nothing in this run was selected by a
human.**

- Date: 2026-12-02 (UTC)
- Harness model: `opencode/deepseek-v4.1-flash-free` (DeepSeek V4.1 Flash Free)
- Intention: "Chill evening rock playlist."
- Inputs (fixed): three confirmed seeds from `results/checkpoint3_seed_confirmation.csv`,
  `data/raw/spotify_tracks.csv`, `data/README.md`.
- Outputs: `results/autonomous/playlist.csv`, `playlist.md`, `ratings_template.csv`,
  `candidate_pool_summary.csv`, `excluded_tracks.csv`, `selection_scores.csv`,
  `run_config.json`, `validation_checks.csv`, `validation_report.md`, `environment.json`.
- Code: `src/02_build_playlist.py`, `src/03_validate_playlist.py`,
  `src/04_write_model_call_log.py`, `src/05_environment_report.py`.
- Model-call log: `logs/model_calls.jsonl`.

Every numbered decision states the choice and the reason. Alternatives considered are
listed where they explain the choice.

---

## 1. Seeds

**Choice:** Use the three `track_id`s in `results/checkpoint3_seed_confirmation.csv` as the
only seeds, without re-identifying the songs by title.

- `2ctvdKmETyOzPb2GiJJT53` — Pink Floyd — Breathe (In the Air)
- `52dm9op3rbfAkc1LGXgipW` — The Rolling Stones — Wild Horses - 2009 Mix
- `1SDiiE3v2z89VxC3aVRKHQ` — Led Zeppelin — Since I've Been Loving You - Remaster

**Reason:** The checkpoint confirms the recordings, including the choice of the 2009 Mix for
"Wild Horses" and the remaster for "Since I've Been Loving You". Re-searching by title would
reintroduce the ambiguity the checkpoint already resolved. The builder verifies all three IDs
exist in the raw file; the validator re-checks the seed features against the raw rows.

**Alternative rejected:** searching by title/artist and choosing again — unnecessary and could
silently substitute a different recording.

## 2. Seed feature values

**Choice:** Read the seed features from the confirmation file (which mirrors the raw rows) and
use them unchanged.

**Reason:** The README states that audio features agree across duplicate rows for the same
`track_id`; the validator confirms this for the seeds and the selected tracks. No seed value
was imputed or rounded.

## 3. Cleaning sequence

**Choice:** In this order:

1. Drop rows with a missing `track_name`, `artists`, or `album_name` (1 row).
2. Keep one row per `track_id`, first occurrence (24,259 rows removed).
3. Drop rows with unknown audio values: `duration_ms == 0`, `tempo == 0`, or
   `time_signature` in `{0, 1}` (1,008 rows).

**Reason:**

- The single missing row is the documented incomplete row (`1kR4gIb7nGxHPI3D2ifs59`); it has
  no usable identity or features.
- `track_id` is the recording identifier. Multiple rows for one ID are genre associations,
  not different recordings. Keeping the first row is the project's documented convention in
  `src/01_data_readme_checks.py` and is deterministic. Features are identical across rows for
  the same ID, so this choice cannot change similarity. Popularity can differ across rows;
  the retained row's value is displayed, and popularity is not used in the distance.
- The README marks `tempo == 0` and `time_signature` 0/1 as unknown/erroneous. No imputation
  was attempted because the README explicitly says zeros are uncertain rather than missing.

**Alternative rejected:** imputing zeros with the median — would invent values the data does
not support.

**Row counts after each step** are in `candidate_pool_summary.csv`.

## 4. Explicit tracks

**Choice:** Do not filter on `explicit`. Explicit tracks are eligible.

**Reason:** The task says "explicit tracks are allowed". The dataset README's clean-catalogue
step (`explicit == False`) is a project convention, not a task requirement, and applying it
would silently over-restrict the pool. All 10 selected tracks happen to have
`explicit == False`; that is an outcome of the ranking, not a filter. The validator records
the count and confirms no explicit filter was applied.

## 5. Artist restriction

**Choice:** Exclude a track when its **primary artist** (first credit before `;`, lower-cased,
trimmed) is exactly `pink floyd`, `the rolling stones`, or `led zeppelin`. This removed 157
unique recordings.

**Reason:** The restriction names the primary artist. Normalising case and whitespace avoids
trivial misses. As an extra check, the validator also rejects any track whose full credit
string contains one of the three names, so a banned artist cannot slip in as a secondary
credit.

## 6. Seed and alternate-version exclusion

**Choice:** Build a version-free title for every raw track by:

- lower-casing and normalising apostrophes/punctuation;
- removing parenthetical or bracketed segments only when they contain a version marker
  (`remaster`, `remastered`, `mix`, `version`, `live`, `mono`, `stereo`, `edit`, `demo`,
  `acoustic`, `deluxe`, `bonus`, or a four-digit year + mix);
- removing a trailing ` - <segment>` only when that segment contains such a marker.

Exclude every raw recording whose version-free title equals one of the three seed titles,
regardless of artist. This removes five recordings:

| Track | Artist | Why |
|---|---|---|
| Wild Horses - 2009 Mix | The Rolling Stones | seed track |
| Wild Horses | The Rolling Stones | alternate version (different ID, 342,586 ms) |
| Since I've Been Loving You - Remaster | Led Zeppelin | seed track |
| Breathe (In the Air) | Pink Floyd | seed track |
| Wild Horses | The Flying Burrito Brothers | cover/alternate recording of the same song |

**Reason:** "Every alternate recording or version of those songs" must cover the known
alternate in the checkpoint note (`4M4Q3JLsUbyTkd5WHty1WB`) and other remaster/mix/live
versions. Matching on the version-free title plus artist-independent exact match is
conservative and catches the Flying Burrito Brothers cover. The three seeds themselves are
already removed by the artist rule; they are still listed here so the audit shows all five
related recordings.

**Deliberately not excluded:** unrelated songs that merely share a generic word, such as
The Prodigy's "Breathe" or Anna Nalick's "Breathe (2 AM)". Their titles do not reduce to the
seed title "breathe in the air". No such track was selected.

**Alternative rejected:** fuzzy string similarity across all titles — would over-exclude
unrelated songs and could not be applied consistently.

`excluded_tracks.csv` lists all five rows with the removal mechanism.

## 7. Genre eligibility

**Choice:** Use the union of all raw genre rows for each track. Keep a track when it has at
least one **core** genre:

`rock`, `alt-rock`, `hard-rock`, `psych-rock`, `punk-rock`, `rockabilly`, `grunge`,
`british`, `indie`, `alternative`

or at least two **adjacent** genres:

`rock-n-roll`, `blues`, `folk`, `guitar`.

**Reason:**

- The dataset labels one recording under up to nine genres. Using only the retained row's
  `track_genre` would make eligibility depend on which genre row happened to come first.
- The intention is rock, so a rock-family gate is justified. The core set covers rock and its
  close subgenres; `british` is included because two of the three seeds carry it and the
  dataset uses it as a broad British-rock label.
- The two-adjacent rule lets genuine blues-rock/folk-rock in only when more than one adjacent
  label supports it, preventing a single stray `folk`/`blues` label from admitting unrelated
  pop.
- Metal, punk, hardcore, emo, industrial, and similar high-intensity subgenres were
  deliberately excluded: they are contrary to "chill evening". This is a judgement about the
  intention, not a claim that those genres are bad.

This step removed 80,509 of 88,574 recordings. That is expected in a 114-genre catalogue where
each genre has only 1,000 rows.

## 8. Chill guardrails

**Choice:** Require:

| Rule | Threshold | Reason |
|---|---|---|
| `energy` | <= 0.60 | Seeds are 0.364–0.389; 0.60 keeps the quiet end of rock and excludes driving/high-intensity tracks. |
| `loudness` | <= −4.5 dB | Seeds are −15.1 to −6.5 dB; excludes loud modern masters, which the features treat as intense. |
| `speechiness` | <= 0.20 | Seeds are 0.025–0.035; avoids rap/spoken-word tracks that could otherwise match on tempo and energy. |
| `tempo` | 70–155 BPM | Seeds are 118.6–139.5 BPM; the range allows half/double-time detection while excluding extremes. The README warns tempo can be half- or double-time. |
| `duration` | 2–10 min | Seeds are 2.8–7.4 min; avoids interludes and long jams that do not fit a playlist slot. |

**Reason:** The seeds occupy a narrow, quiet slice of rock. Hard guardrails make the
"chill" part of the intention explicit and stop the distance metric from rewarding a track
that is merely close on average while being, for example, much louder or much more energetic.
The thresholds are deliberately a little wider than the seed envelope so the pool is not
limited to near-copies of the seeds.

This step removed 5,823 of 8,065 rock-eligible recordings, leaving 2,242.

## 9. Seasonal/holiday exclusion

**Choice:** Exclude track titles containing `christmas`, `xmas`, `santa`, `noel`, `jingle`,
`snow`, `winter wonderland`, or `new year` (167 recordings).

**Reason:** The intention is a general chill evening rock playlist, not a seasonal one.
Trial rankings put Christmas material near the top because its features are quiet and
acoustic. Excluding it is a documented editorial rule, applied before ranking, not a
post-hoc deletion of an inconvenient result. The excluded titles remain in the catalogue.

## 10. Features used

**Choice:** Use nine continuous features:

`danceability`, `energy`, `loudness`, `speechiness`, `acousticness`, `instrumentalness`,
`liveness`, `valence`, `tempo`.

**Reason:**

- These describe the musical character the intention refers to (intensity, texture, vocal
  character, mood, speed).
- `key` is categorical and the local file has no documented "no key" code; `mode` is binary
  and does not determine emotion; `time_signature` has undocumented codes 0 and 1.
- `duration_ms` is not a mood; it is handled as a guardrail instead.
- `popularity` is a platform score, not a musical property. The README says to use it only
  as a secondary tie-breaker. It is reported in the playlist but excluded from similarity
  and filtering.
- No lyrics, language, listening history, or personal ratings exist in the data, so none are
  inferred.

## 11. Standardisation

**Choice:** Convert each feature to a z-score using the mean and **population** standard
deviation of the eligible pool (2,075 rows), and store the z-scores in `playlist.csv`.

**Reason:** Tempo is in BPM, loudness in dB, and the rest are 0–1, so raw distances would be
dominated by tempo. Z-scoring puts them on a comparable scale.

**Alternative rejected — median/IQR scaling:** `instrumentalness` is zero-inflated; its
interquartile range in the pool is essentially zero, which produced a seed-centroid z-score
of about 55 in a trial and let one feature dominate the ranking. Population z-scores are
stable here and easy to reproduce.

**Alternative rejected — percentile ranks:** bounded and robust, but it compressed all
distances into a narrow band and made the ranking nearly flat, so it offered less
discrimination among close candidates.

The scaling parameters are recomputed from the eligible pool, not from the raw 114,000 rows,
so excluded genres and guardrail failures do not shift the scale. The validator rebuilds the
pool and recomputes the z-scores independently.

## 12. Similarity and weights

**Choice:** Weighted Euclidean distance from the mean z-score of the three seeds:

```
d(t) = sqrt( sum_f w_f * (z_f(t) - mean_seed_z_f)^2 / sum_f w_f )
```

Weights:

| Feature | Weight | Reason |
|---|---:|---|
| energy | 1.6 | primary intensity signal for "chill" |
| loudness | 1.2 | production intensity; complements energy |
| tempo | 1.0 | speed; important for a relaxed evening but noisy |
| acousticness | 1.0 | texture shared by two of the three seeds |
| valence | 0.7 | mood; the seeds are low-valence, but valence is not emotion |
| danceability | 0.6 | secondary; the seeds are not dance tracks |
| speechiness | 0.4 | mostly guards against rap/spoken; already hard-capped |
| liveness | 0.4 | noisy live/studio estimate; low weight |
| instrumentalness | 0.3 | the seeds disagree sharply (0.0107–0.728), so it carries little signal |

**Reason:** The intention is a mood, and energy/loudness/tempo/acousticness are the closest
available proxies. Low weights on noisy or internally inconsistent features prevent a single
unreliable value from deciding the playlist.

**Known limitation:** The seeds are heterogeneous — acousticness ranges from 0.0021 to 0.687
and instrumentalness from 0.0107 to 0.728. A centroid is a compromise, not a real "average
song". The trade-off is documented rather than hidden. Using the nearest seed instead would
favour one seed's character and weaken the connection to the other two.

## 13. Duplicate and version handling in selection

**Choice:**

1. Build a song key from the version-free title + primary artist (the same normalisation as
   decision 6).
2. Keep only the closest-scoring version of each song in the selection pool (331 versions
   collapsed).
3. Allow at most one track per primary artist.

**Reason:**

- The README's rule keeps distinct versions in the catalogue because they may be genuinely
  different recordings. It does not follow that a 10-track playlist should contain two
  versions of the same song: that wastes a slot and looks like a duplicate error.
- Album name alone is not a reliable identifier (compilation duplicates and remasters can
  share titles but differ in features), so the key uses title + artist, and the choice between
  versions is made by the same audio similarity used for everything else.
- One track per primary artist increases variety across the ten slots. With 1,744 candidate
  songs this constraint never binds in a way that forces a bad pick.

**Note:** This does not merge or delete catalogue rows. `data/raw/spotify_tracks.csv` is
untouched; the rule applies only to the playlist selection.

## 14. Diversity-aware selection (MMR)

**Choice:** Select greedily with maximal marginal relevance:

```
pick = argmax_i [ relevance_i - 0.25 * max_similarity(i, already_selected) ]
```

where `relevance = 1 - distance / max_distance` and similarity is `1 -` the normalized
weighted distance between candidates.

**Reason:** Pure top-10 by distance produced several tracks that were near-neighbours of each
other in feature space. A mild penalty (λ = 0.25) keeps relevance dominant while avoiding a
playlist of ten interchangeable tracks. The λ value is documented in `run_config.json` and is
the only diversity parameter.

## 15. Playlist order

**Choice:** Order the final ten by ascending distance (closest first). The MMR selection order
is also stored in `playlist.csv` as `selection_order`.

**Reason:** A listener-facing order should put the closest matches first; the MMR order is an
algorithmic artifact and is kept only for audit. No claim is made that the order is a designed
emotional arc.

## 16. Popularity

**Choice:** Do not use popularity in eligibility, in the distance, or in MMR. It is reported in
`playlist.csv` and used only as a secondary tie-breaker when two selected tracks have exactly
the same distance (none do).

**Reason:** README section 2 says popularity is a platform score, not a musical feature, and
section 3.4 says to use the maximum observed value only as a secondary tie-breaker. Distance
is never exactly tied in this run, so the tie-break did not affect the result.

## 17. Ratings

**Choice:** Create `ratings_template.csv` with one row per playlist entry and empty `rating`
and `notes` cells. Never populate them.

**Reason:** The task requires a blank template, and ratings are the user's input. Inventing
ratings would be a fabrication and would make any later evaluation meaningless. The validator
fails if any rating cell is non-blank.

## 18. Model calls

**Choice:** Record the in-session analytical decisions in `logs/model_calls.jsonl`, one JSON
object per line, with `prompt`, `output`, `model`, `timestamp`, `script`, and `purpose`.

**Reason:** The task requires a model-call log. No external model API was called; the calls
are the harness model's decisions that shaped the method. Each record names the script that
consumes the decision and the logger that recorded it (`recorded_by`), so the provenance is
explicit. `run_metadata.md` records the harness model identifier.

## 19. No user checkpoints

**Choice:** Make every decision above without asking the user to choose, and mark all of them
as independent.

**Reason:** The task explicitly says there are no user checkpoints and forbids asking the user
to choose between options. The decision log is the substitute for approval: it gives the
reason for each choice so the result can be audited or challenged later.

---

## Result

Ten tracks, one per primary artist, all non-explicit, all inside the documented rules:

| # | Track | Artist | Distance |
|---:|---|---|---:|
| 1 | Old Pine | Ben Howard | 0.242 |
| 2 | Soldier of Fortune | Deep Purple | 0.276 |
| 3 | Sailing | Rod Stewart | 0.381 |
| 4 | Yellow Ledbetter | Pearl Jam | 0.385 |
| 5 | Something - Remastered 2009 | The Beatles | 0.392 |
| 6 | Co-op | Bess Atwell | 0.406 |
| 7 | Without You - Remastered 2010 | Badfinger | 0.423 |
| 8 | Catch The Rainbow | Rainbow | 0.441 |
| 9 | There's A Place | Roo Panes | 0.443 |
| 10 | Morning Has Broken - Remastered 2021 | Yusuf / Cat Stevens | 0.446 |

`playlist.csv` contains the track IDs, all nine raw feature values, the z-scores used, the
distance, and the relevance score.

## Limitations

- The dataset is genre-balanced (1,000 rows per genre) and is not a representative sample of
  listeners or of rock. Genre labels are catalogue labels and are noisy; the `british` label in
  particular is broad and admits folk/indie material.
- Audio features are algorithmic estimates, not measurements of perceived mood. They cannot
  show that a listener will enjoy a track, and valence is not emotion.
- The data has no lyrics, language, listening history, or ratings, so the playlist cannot be
  personalised beyond the three seeds.
- Distinct versions of non-seed songs are kept in the catalogue; only one version per song is
  allowed in the playlist, by decision 13.
- The seeds disagree on acousticness and instrumentalness, so a single centroid is a
  compromise. A different weighting would produce a different but equally defensible list.
- Tempo may be half- or double-time, so tempo distance can misrank tracks; the guardrail range
  is wide for that reason.
- No claim is made that these are the "best" ten tracks, only that they are the deterministic
  output of the documented method under the fixed inputs.
