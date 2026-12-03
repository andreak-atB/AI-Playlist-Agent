# results/autonomous — checkpoint 3 autonomous run

This folder contains the complete autonomous-run outputs. The run had no user checkpoint and no
user approval step.

## Read in this order

1. `playlist.md` — the 10-track “chill evening rock” playlist with measured comparisons and
   labelled interpretations.
2. `method.md` — the plain-English method.
3. `decision_log.md` — every analytical choice and its reason, marked as an independent choice.
4. `checks.csv` — 24 validation checks (all passed).
5. `recommendations.csv` — the full machine-readable playlist, including all feature values used.
6. `ratings_template.csv` — empty rating template for the user.

## Files

| File | What it is |
|---|---|
| `recommendations.csv` | 10 tracks: rank, IDs, titles, artists, albums, genres, durations, explicit flags, popularity, distance, nine raw features, nine z-scores |
| `checks.csv` | Dataset membership, seed/alternate-version exclusion, artist restriction, duplicates, playlist size, feature completeness, genre gate, raw hash |
| `row_counts.csv` | Every row-count change and its reason |
| `seed_centroid.csv` | Seed centroid and eligible-pool standardization parameters |
| `candidate_ranking_top50.csv` | Top 50 ranked candidates, with selection status and skip reasons |
| `playlist_explanations.csv` | Measured feature comparisons for each selected track |
| `duplicate_entries_collapsed.csv` | Kept and dropped `track_id`s for each collapsed duplicate catalogue entry |
| `summary_metrics.csv` | Headline counts and playlist-level descriptive means |
| `ratings_template.csv` | Empty rating template; the agent never fills it |
| `method.md` | Method description |
| `decision_log.md` | Choices, reasons, and approval status |
| `playlist.md` | Playlist write-up with explanations |
| `instructions.md` | Task instructions preserved |
| `run_metadata.md` | Model, environment, commands, inputs, outputs, reproduction |
| `code/02_build_playlist.py` | Preserved copy of the runnable script |

The runnable source is also at `src/02_build_playlist.py`. The derived eligible-pool table is at
`data/derived/checkpoint3_autonomous_eligible_pool.csv`.

## Headline

- 10 tracks, 10 different primary artists, 5 catalogue genres.
- 892 duplicate catalogue entries collapsed before ranking; distinct versions kept.
- All 24 checks pass.
- No seed track, alternate seed version, or excluded seed artist appears.
- The raw file SHA-256 is unchanged before and after the run.
