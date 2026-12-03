# Method — checkpoint 3 autonomous run

**Script:** `src/02_build_playlist.py` (preserved copy:
`results/autonomous/code/02_build_playlist.py`)

**Inputs:** `data/raw/spotify_tracks.csv` (SHA-256
`B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD`),
`results/checkpoint3_seed_confirmation.csv`, and the three fixed seed IDs.

**Outputs:** `results/autonomous/recommendations.csv`, `checks.csv`, `row_counts.csv`,
`seed_centroid.csv`, `candidate_ranking_top50.csv`, `playlist_explanations.csv`,
`duplicate_entries_collapsed.csv`, `ratings_template.csv`, `summary_metrics.csv`,
`decision_log.md`, `method.md`, `run_metadata.md`, `instructions.md`, `playlist.md`, and
`code/`. A derived eligible-pool table is written to
`data/derived/checkpoint3_autonomous_eligible_pool.csv`.

Every row-count change is printed by the script and saved in `row_counts.csv`.

---

## 1. What the task fixes

- Three seed recordings:
  - Pink Floyd — “Breathe (In the Air)” — `2ctvdKmETyOzPb2GiJJT53`
  - The Rolling Stones — “Wild Horses - 2009 Mix” — `52dm9op3rbfAkc1LGXgipW`
  - Led Zeppelin — “Since I've Been Loving You - Remaster” — `1SDiiE3v2z89VxC3aVRKHQ`
- Intention: “Chill evening rock playlist.”
- Explicit tracks allowed.
- No recommendation whose primary artist is Pink Floyd, The Rolling Stones, or Led Zeppelin.
- No seed song and no alternate recording or version of a seed song.
- Exactly 10 recommendations.

## 2. Cleaning and exclusions

Starting from the raw file (114,000 rows, 21 columns):

| Step | Rows before | Rows after | Removed | Reason |
|---|---:|---:|---:|---|
| Drop row with missing title/artist/album | 114,000 | 113,999 | 1 | Unidentifiable record |
| Deduplicate by `track_id` | 113,999 | 89,740 | 24,259 | Same recording repeated across genre rows |
| Exclude three seed `track_id`s | 89,740 | 89,737 | 3 | Seed recordings cannot be recommendations |
| Exclude seed primary artists | 89,737 | 89,582 | 155 | Fixed restriction (Pink Floyd, The Rolling Stones, Led Zeppelin) |
| Exclude seed song families | 89,582 | 89,582 | 0 | Fixed restriction; already covered by artist exclusion here |
| Drop `tempo == 0` | 89,582 | 89,425 | 157 | Tempo zero treated as unknown, not 0 BPM |
| Drop `duration_ms == 0` | 89,425 | 89,425 | 0 | No remaining zero-duration rows |
| Keep rock-family genres | 89,425 | 10,387 | 79,038 | Intention-eligibility gate for “rock” |
| Collapse duplicate catalogue entries | 10,387 | 9,495 | 892 | Same family, identical duration and all 12 audio features; keep one entry |

There is **no explicit filter**: 7,704 explicit tracks remain in the clean catalogue. The final
playlist contains 0 explicit tracks, but that is an outcome, not a filter.

The seed song-family key is **normalized title + primary artist**. Normalization lower-cases,
removes bracketed asides, and cuts at `" - "`. This is what excludes the alternate Wild Horses
recording `4M4Q3JLsUbyTkd5WHty1WB` (`Wild Horses`) alongside the seed `52dm9op3rbfAkc1LGXgipW`
(`Wild Horses - 2009 Mix`).

The rock-family set is: `alt-rock`, `alternative`, `british`, `emo`, `garage`, `grunge`,
`hard-rock`, `indie`, `j-rock`, `power-pop`, `psych-rock`, `punk`, `punk-rock`,
`rock`, `rock-n-roll`, `rockabilly` (16 catalogue genres). `indie-pop` is excluded because its
label is explicitly pop rather than rock.

Within the remaining pool, the project's duplicate/version rule is applied. Entries in the same
normalized title + primary artist family with identical `duration_ms` and all 12 audio features
are **duplicate entries**; only one is kept (highest `popularity_max`, then lowest `track_id`).
Entries whose duration or any feature differs are **distinct versions** and remain in the pool.
The kept and dropped IDs are saved in `duplicate_entries_collapsed.csv`.

## 3. Feature representation

Nine features are used: `danceability`, `energy`, `loudness`, `speechiness`, `acousticness`,
`instrumentalness`, `liveness`, `valence`, `tempo`.

Each feature is standardized on the **eligible pool** (9,495 tracks):

\[
z = \frac{x - \mu_{\text{pool}}}{\sigma_{\text{pool}}}
\]

where \(\sigma\) uses population standard deviation (`ddof=0`). The three seeds are transformed
with the same \(\mu\) and \(\sigma\), so the seed centroid and the candidates live on one scale.
`seed_centroid.csv` records every pool mean and standard deviation.

The seed centroid is the equal-weight mean of the three seeds' z-scores. A candidate's score is
the Euclidean distance to that centroid:

\[
d = \sqrt{\sum_{j=1}^{9}(z_{ij} - \bar{z}_{j})^2}
\]

Lower distance means the candidate is closer to the three seeds across all nine features jointly.
The distance is a descriptive similarity score, not a predicted enjoyment score.

## 4. Ranking and selection

Candidates are sorted by:

1. distance ascending,
2. `popularity_max` descending (tie-break only),
3. `track_id` ascending (deterministic final tie-break).

`popularity_max` is the maximum popularity observed for that `track_id` across raw genre rows.
Popularity is not a primary ranking signal; all ten selections are separated by distance.

The script then walks the ranked list and takes the first ten tracks that satisfy:

- **no repeated primary artist** (independent choice for diversity), and
- **no repeated song family** (one version per normalized title + primary artist).

This greedy rule is deterministic and keeps the closest eligible track for each new artist.
`candidate_ranking_top50.csv` shows the ranked candidates and why any close candidate was
skipped.

## 5. Validation

`checks.csv` records 24 checks, all passed:

- raw file SHA-256 at start and end;
- row and column counts;
- exactly three seed records and feature match with the confirmation file;
- clean-catalogue and deduplicated counts;
- explicit tracks allowed;
- every recommended track exists in the raw dataset;
- no seed track ID, no alternate seed recording, and no excluded primary artist in the playlist;
- exactly 10 tracks, unique `track_id`s, unique primary artists, unique song families;
- all nine features present and all tempo values positive;
- all playlist genres inside the declared rock-family set;
- seed song families absent from the eligible pool;
- no duplicate-entry signature remains in the eligible pool, and every collapse is recorded.

## 6. What this method does not do

- It does **not** use lyrics, audio previews, listening history, or external services.
- It does **not** claim the playlist will be enjoyed. Fit is for the user to rate later.
- It does **not** make causal claims about supervision or about music and mood.
- It does **not** fill in `ratings_template.csv`; those cells are for the user.

## 7. Reproduction

From the project root:

```powershell
uv sync
uv run python src/02_build_playlist.py
```

The script is deterministic and uses no random numbers, so no random seed is needed. It rewrites
the same CSVs on each run.
