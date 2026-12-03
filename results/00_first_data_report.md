# First data report — dataset profile

**Project:** Personal playlist recommendation agent  
**Date:** 2026-11-12  
**Revised:** 2026-11-27  
**Scope:** Data-quality and feasibility report. This is not a playlist and contains no suitability ratings.  
**Source:** `src/00_dataset_profile.py`; duplicate/version counts revised from `src/01_data_readme_checks.py`  
**Tables:** `results/00_dataset_profile.csv`, `00_cleaning_counts.csv`, `00_duplicate_conflicts.csv`, `00_feature_summary.csv`, `00_popularity_correlations.csv`, `00_zero_counts.csv`, `01_data_readme_checks.csv`

The raw file was read only. No recommendations have been generated for the formal study.

## 1. Raw file integrity

| Check | Value | Source |
|---|---|---|
| File | `data/raw/spotify_tracks.csv` | — |
| SHA-256 | `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD` | `00_dataset_profile.csv` |
| Rows | 114,000 | `00_dataset_profile.csv` |
| Columns | 21 (20 data columns + unnamed index) | `00_dataset_profile.csv` |
| Unique `track_id` values | 89,741 | `00_dataset_profile.csv` |
| Extra rows repeating an ID | 24,259 | `00_dataset_profile.csv` |
| Maximum rows for one ID | 9 | `00_dataset_profile.csv` |

## 2. Cleaning pipeline

| Step | Rows | Reason | Source |
|---|---:|---|---|
| Raw file | 114,000 | Starting point | `00_cleaning_counts.csv` |
| Drop row missing title, artist, and album | 113,999 | Cannot identify or explain the track | `00_cleaning_counts.csv` |
| Deduplicate by `track_id` | 89,740 | Same recording repeated across genre rows | `00_cleaning_counts.csv` |
| Keep `explicit == False` | 82,036 | Clean-only requirement | `00_cleaning_counts.csv` |
| Distinct title + primary artist works | 74,088 | Playlist-level song identity | `00_dataset_profile.csv` |

The clean catalogue keeps all 82,036 track IDs. The last line is not another row filter: it is the number of distinct songs after grouping by normalized title and primary artist for playlist selection.

## 3. Column meanings and units

| Column | Meaning / unit | Notes |
|---|---|---|
| `Unnamed: 0` | Original row index | Not a feature |
| `track_id` | Spotify track identifier | Repeated across genre rows |
| `artists` | Semicolon-separated artist credits | Primary artist is the first credit |
| `album_name` | Album title | Text |
| `track_name` | Track title | Text |
| `popularity` | 0–100 platform popularity | Conflicting values for 720 IDs; tie-breaker only |
| `duration_ms` | Duration in milliseconds | No zeros remain after dropping the incomplete row |
| `explicit` | Boolean | Clean-only filter uses `False` |
| `danceability` | 0–1 | Algorithmic estimate |
| `energy` | 0–1 | Algorithmic estimate |
| `key` | 0–11 pitch class | Coded, not continuous |
| `loudness` | dB | Usually negative |
| `mode` | 0 = minor, 1 = major | Coded |
| `speechiness` | 0–1 | Algorithmic estimate |
| `acousticness` | 0–1 | Algorithmic estimate |
| `instrumentalness` | 0–1 | Algorithmic estimate |
| `liveness` | 0–1 | Algorithmic estimate |
| `valence` | 0–1 | Algorithmic estimate of positivity |
| `tempo` | BPM | 157 zeros in the clean catalogue, likely unknown |
| `time_signature` | Estimated beats per bar | 162 zeros in the clean catalogue, likely unknown |
| `track_genre` | Catalogue genre label | A label, not a perceptual measurement |

These are measured dataset values, but they are Spotify’s algorithmic estimates, not direct measurements of listening experience. “Energy 0.31” is measured; “restrained” is an interpretation.

Exact zero counts in the clean catalogue are saved in `00_zero_counts.csv`: tempo 157, time_signature 162, energy 1, acousticness 36, duration_ms 0.

## 4. Feature summary — clean catalogue

82,036 tracks. Source: `00_feature_summary.csv`.

| Feature | Mean | Median | Std. dev. | Min | Max |
|---|---:|---:|---:|---:|---:|
| Danceability | 0.556 | 0.570 | 0.175 | 0.000 | 0.985 |
| Energy | 0.627 | 0.670 | 0.261 | 0.000 | 1.000 |
| Loudness | −8.673 | −7.318 | 5.339 | −49.531 | 4.532 |
| Speechiness | 0.076 | 0.047 | 0.088 | 0.000 | 0.963 |
| Acousticness | 0.338 | 0.201 | 0.342 | 0.000 | 0.996 |
| Instrumentalness | 0.185 | 0.000 | 0.332 | 0.000 | 1.000 |
| Liveness | 0.215 | 0.131 | 0.193 | 0.000 | 1.000 |
| Valence | 0.470 | 0.456 | 0.266 | 0.000 | 0.995 |
| Tempo | 122.096 | 122.052 | 30.063 | 0.000 | 243.372 |

## 5. Duplicate investigation

Source: `00_dataset_profile.csv`, `00_duplicate_conflicts.csv`, and `01_data_readme_checks.csv`. In the `00_*` tables, `duplicate_extra_rows` counts rows; `title_artist_extra_rows` and `title_artist_duration_extra_rows` count extra track IDs.

- 24,259 extra rows repeat an existing `track_id`; the maximum is 9 rows for one ID.
- Across duplicate track IDs, all audio features and track-level metadata (title, artist, album, duration, explicit) agree. `track_genre` differs because it is the row-level association. The only conflicting track-level field is `popularity`, for 720 track IDs.
- 16,299 tracks appear in more than one genre; the maximum is 9 genres.
- 4,906 title + primary-artist groups have more than one track ID, covering 22,218 rows, 13,670 unique track IDs, and 8,764 extra track IDs.
- 3,405 title + primary-artist + duration groups have more than one track ID, covering 6,761 extra track IDs.

Of the 4,906 multi-ID groups, 2,329 have identical duration and audio features across IDs; these are duplicate entries. The other 2,577 differ in duration or at least one audio feature; these are distinct versions.

**Rule:** use `track_id` for the exact recording and normalized title + primary artist for the song family. Across different IDs in a family, identical duration + all audio features = duplicate entry; include only one in the shortlist and playlist, and record which `track_id` was used. Different duration or features = distinct version; keep it in the catalogue and shortlist. For the formal playlists, ask whether both versions should be eligible; default to one version per song unless the user says otherwise. Album name alone does not decide. When popularity conflicts across duplicate IDs, use the maximum observed value only as a tie-breaker.

*Revised 2026-11-27 to distinguish duplicate entries from distinct versions and to correct “extra rows” to “extra track IDs.” The corrected counts are in `01_data_readme_checks.csv`.*

## 6. Popularity as a secondary signal

Source: `00_popularity_correlations.csv`. Spearman correlations use the maximum popularity per track ID.

| Feature | Spearman ρ with popularity |
|---|---:|
| Danceability | 0.043 |
| Energy | −0.006 |
| Loudness | 0.072 |
| Speechiness | −0.080 |
| Acousticness | 0.010 |
| Instrumentalness | −0.124 |
| Liveness | −0.002 |
| Valence | −0.016 |
| Tempo | 0.007 |

The strongest absolute association is 0.124 with instrumentalness. This is descriptive, not causal. It supports treating popularity as a minor tie-breaker, not a primary ranking feature.

## 7. Three claims checked by hand

| # | Claim | Independent check | Verdict |
|---|---|---|---|
| 1 | The raw file has 114,000 rows and 89,741 unique track IDs, so 24,259 rows repeat an existing ID. | `00_dataset_profile.csv`: raw_rows 114,000; unique_track_ids 89,741; duplicate_extra_rows 24,259 | **Correct** |
| 2 | Among duplicate track IDs, audio features and track-level metadata agree; popularity is the only conflicting track-level field, for 720 IDs. | `00_duplicate_conflicts.csv`: popularity 720; no other field appears | **Correct** |
| 3 | After dropping the incomplete row, deduplicating by track ID, and keeping clean tracks, the pool has 82,036 tracks forming 74,088 title + primary-artist groups (recorded as `clean_primary_artist_works`). | `00_cleaning_counts.csv`: 82,036; `00_dataset_profile.csv`: clean_primary_artist_works 74,088 | **Correct** |

**Audit result: 3 of 3 claims correct.**

**Correction:** an earlier draft reported 74,306 works using the full `artists` credit. The agreed rule uses the primary artist, which gives 74,088. The difference is 218 collaboration groups. The corrected figure is used here as a title + primary-artist grouping count, not a final playlist count. The earlier value is retained in the conversation and recorded in `mistakes.md`.

## 8. What this means for the next step

- The raw data is usable, but it needs the documented deduplication rule above.
- Popularity is weak and internally inconsistent; it can break near-ties but should not drive selection.
- The clean pool of 82,036 tracks is large enough for recommendations.
- The next step is the seed lookup, not a playlist. Exact recording matches matter, and ambiguous matches must be resolved before ranking.

## 9. First checks for the user

1. Confirm the SHA-256 and the 114,000-row shape.
2. Inspect two duplicate `track_id`s and confirm that audio features are identical while popularity or genre differs.
3. Inspect one title + primary-artist group with multiple IDs and decide whether it is a duplicate entry (identical duration + audio features) or a distinct version (different duration or features).
4. When the five seeds are provided, confirm title, artist, album, duration, and `track_id` before generation.

## 10. Next step

Provide five seed songs (title + artist, plus `track_id` if known) and a one-sentence intention for the set. The next script will look up exact recordings, show ambiguous matches, and resolve them before any recommendation is generated.
