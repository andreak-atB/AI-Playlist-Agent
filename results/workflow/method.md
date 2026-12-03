# Method — supervised run, checkpoint 3

**Run:** supervised copy, outputs in `results/workflow/`.
**Date:** 2026-11-28 to 2026-11-30.
**Scripts:** `src/02_build_candidate_pool.py`, `src/03_rank_candidates.py`, `src/04_select_playlist.py`, `src/05_validate_and_export.py`.
**Inputs:** `data/raw/spotify_tracks.csv` (read-only, SHA-256 checked), `results/checkpoint3_seed_confirmation.csv`.
**Approved decisions:** `decision_log.md`.

## 1. Task

Build a 10-track playlist from three confirmed seed recordings for the intention "Chill evening rock playlist", with explicit tracks allowed and no track by Pink Floyd, The Rolling Stones or Led Zeppelin, and no seed song or version of a seed song.

## 2. Candidate pool

`src/02_build_candidate_pool.py` builds the pool and logs every row-count change in `candidate_pool_counts.csv`:

| Step | Rows before | Rows after |
|---|---:|---:|
| Raw file | 114,000 | 114,000 |
| Drop the one row with missing title/artist/album | 114,000 | 113,999 |
| One row per `track_id` | 113,999 | 89,740 |
| Duration 45 s to 10 min inclusive | 89,740 | 88,915 |
| At least one core-rock label | 88,915 | 7,291 |
| Exclude seed primary artists | 7,291 | 7,180 |
| Exclude seed song families | 7,180 | 7,180 |
| Exclude a flagged same-title cover | 7,180 | 7,179 |
| Collapse identical duplicate entries | 7,179 | 6,359 |

- Genre rows are merged into a label list; a track qualifies if **any** label is in `rock`, `alt-rock`, `hard-rock`, `psych-rock`, `punk-rock`, `punk`, `rock-n-roll`, `rockabilly`, `grunge`. No primary genre is assigned.
- `popularity` is the maximum across the track's rows; conflicts are flagged.
- `tempo == 0` tracks are kept with tempo weight 0 in the distance. The pool contains none: all 157 unknown-tempo rows carry non-rock labels.
- Duplicate entries (same normalized title + primary artist, identical duration and all nine features) collapse to the smallest `track_id`; 336 groups and 820 IDs were collapsed.
- Seed exclusion: the three seed IDs, the alternate Wild Horses ID `4M4Q3JLsUbyTkd5WHty1WB`, and the three seed primary artists. The seed-family step removed 0 because the artist step already removed those tracks; the IDs are checked separately in `checks.csv`.
- A same-title track by another artist, The Flying Burrito Brothers' "Wild Horses", was flagged and excluded as a cover after user confirmation (`seed_title_match_review.csv`).

Final pool: 6,359 tracks, 5,905 song families, 1,488 primary artists, 301 explicit.

## 3. Similarity

- Nine features: danceability, energy, loudness, speechiness, acousticness, instrumentalness, liveness, valence, tempo.
- Z-scores use pool means and standard deviations (`feature_scaling.csv`).
- Distance is the weighted root-mean-square difference from the three-seed centroid in z-units. All weights are 1; tempo would receive weight 0 for an unknown-tempo track, but none exists.
- Each track also has its distance to each seed; the nearest seed is reported.

## 4. Selection

- Rank by distance (4 decimal places for tie comparisons), then popularity descending, then `track_id` ascending.
- Keep one recording per normalized title + primary artist family: the version closest to the centroid. One lower-ranked "Seasons" version was skipped.
- Primary artists may repeat and there is no genre cap; both were reported rather than constrained.
- The 15-track shortlist was shown and approved; the final 10 are its top 10.

## 5. Explanations

`explanations.md` gives, for each pick: energy, valence, acousticness and tempo against the seed centroid with the standardized difference; distance to the centroid and to each seed; all genre labels; duration; explicit flag; popularity; and one authored interpretation sentence containing no numeric claims.

## 6. Verification

`src/05_validate_and_export.py` re-reads the raw CSV and checks, independently of the exported tables:

- the raw hash, the three seed rows, and every recommended `track_id`;
- title, artists, album, duration, explicit flag, all nine feature values and the maximum popularity against the raw rows;
- seed IDs, the alternate seed version, seed artists, seed families, seed titles and the flagged cover;
- core-rock eligibility, duration window, one version per family, playlist size and unique IDs;
- recomputation of the scaling, centroid, centroid distance and per-seed distances from raw values;
- parsing of `explanations.md` and recomputation of every numeric claim;
- the ratings template.

Results: 154 checks, 0 failed; 220 explanation claims, 220 passed.

## 7. Limits

- The pool is a genre-scoped slice of a balanced 114-genre catalogue, not a sample of Spotify or of listeners.
- Audio features are algorithmic estimates. Instrumentalness is inflated by the Breathe seed (0.728 against a pool mean of 0.040) and contributes about 26% of shortlist distance; a diagnostic without it overlaps the shortlist in 3 of 15 places (`sensitivity_no_instrumentalness.csv`). The approved equal-weight method was kept.
- The playlist leans on the Led Zeppelin seed's neighbourhood: 14 of 15 shortlisted tracks are nearest to it, 1 to Wild Horses, none to Breathe.
- Feature similarity describes musical proximity, not enjoyment. No causal claims are made.
